"""Tests for the six bundled bash scripts — run from this directory.

cd skills/subagent-driven-development/scripts && uv run --with pytest \
  python -m pytest -q

These are bash, not Python, so each test drives the script as a subprocess and
asserts on exit code, stdout, and written files. That keeps this repo on one test
runner instead of adding bats/shunit2 for six files.
"""

import hashlib
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent
SDD_REPO = SCRIPTS / 'sdd-repo'
WORKSPACE = SCRIPTS / 'sdd-workspace'
TASK_BRIEF = SCRIPTS / 'task-brief'
REVIEW_PACKAGE = SCRIPTS / 'review-package'
TEST_RUN = SCRIPTS / 'test-run'

# Sanitised so the suite doesn't inherit the user's global/system git config
# (commit.gpgsign, core.hooksPath, init.templateDir, ...). Without this, a
# setup `git commit` can fail silently and the real cause surfaces as a
# confusing downstream assertion on the script under test.
GIT_ENV = {**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_NOSYSTEM': '1'}

NEW_PROJECT = "If this is a new project, run 'git init' and make a first commit, then rerun."

PLAN = """\
# Demo Plan

## Global Constraints

- Python 3.13 via uv.
- Single quotes over double.

---

### Task 1: First thing

- [ ] **Step 1: do it**

```markdown
### Task 99: this heading is inside a fence and is content, not a boundary
```

#### Sub-step detail

A heading deeper than the task's own is content, not a boundary.

### Task 2: Second thing

- [ ] **Step 1: other**

### Notes

A same-level heading that is not a Task still ends Task 2's brief.

## Verification

This trailing section must not leak into Task 2's brief.
"""

# Global Constraints with ### subsections and plan-wide ## siblings after it:
# the shape of a real plan whose spec quotes, decisions and project rules sat
# under seven ### headings that every brief lost.
SUBSECTIONED_PLAN = """\
# Subsectioned Plan

## Global Constraints

Every task's requirements include this section.

### Global Constraints from the spec, verbatim

- Window size is 128 tokens.

```markdown
## 4. Design
```

### Project rules

- Single quotes over double.

## Workspace

Worktree path for this plan.

## Pre-flight

- [ ] **Step 1: Confirm the workspace**

### Task 1: First thing

- [ ] **Step 1: do it**
"""


def run(*argv, cwd=None, env=GIT_ENV):
    return subprocess.run(
        [str(a) for a in argv], cwd=cwd, capture_output=True, text=True, env=env
    )


def outside_env(path):
    '''GIT_ENV with git's upward search stopped at path, so no repository above it is found.'''
    return {**GIT_ENV, 'GIT_CEILING_DIRECTORIES': str(path)}


def git(*argv, cwd):
    """Run a git command that arranges test state (not the call under test)
    and assert it succeeded — a silent failure here must not surface as a
    confusing assertion failure against sdd-workspace/task-brief/review-package."""
    result = run('git', *argv, cwd=cwd)
    assert result.returncode == 0, result.stderr
    return result


@pytest.fixture
def repo(tmp_path):
    """A throwaway git repo containing the demo plan."""
    git('init', '-q', tmp_path, cwd=tmp_path)
    git('config', 'user.email', 't@example.invalid', cwd=tmp_path)
    git('config', 'user.name', 'T', cwd=tmp_path)
    (tmp_path / 'plan.md').write_text(PLAN)
    return tmp_path


# ── sdd-repo ─────────────────────────────────────────────────────────────


def test_sdd_repo_prints_the_top_level_from_a_subdirectory(repo):
    (repo / 'sub').mkdir()
    result = run(SDD_REPO, cwd=repo / 'sub')
    assert result.returncode == 0, result.stderr
    assert Path(result.stdout.strip()).resolve() == repo.resolve()


def test_sdd_repo_with_commit_refuses_a_repository_with_no_commit(repo):
    assert run(SDD_REPO, cwd=repo).returncode == 0
    result = run(SDD_REPO, '--with-commit', cwd=repo)
    assert result.returncode == 2
    first, second = result.stderr.splitlines()[:2]
    assert first.startswith('SDD scripts must run from inside the git working tree')
    assert first.endswith(NEW_PROJECT)
    assert second.startswith('git said: fatal:')


def test_sdd_repo_refuses_outside_a_working_tree(tmp_path):
    result = run(SDD_REPO, cwd=tmp_path, env=outside_env(tmp_path))
    assert result.returncode == 2
    assert NEW_PROJECT in result.stderr
    assert 'git said: fatal: not a git repository' in result.stderr


def test_sdd_repo_rejects_any_other_argument(repo):
    result = run(SDD_REPO, '-C', repo, cwd=repo)
    assert result.returncode == 2
    assert 'usage: sdd-repo [--with-commit]' in result.stderr


# ── sdd-workspace ────────────────────────────────────────────────────────


def test_workspace_is_created_inside_the_working_tree(repo):
    """Not under .git/ — Claude Code denies agent writes to that protected path,
    which would block an implementer subagent from writing its report."""
    result = run(WORKSPACE, repo / 'plan.md', cwd=repo)
    assert result.returncode == 0
    printed = Path(result.stdout.strip())
    assert printed.resolve() == (repo / '.sdd' / 'plan').resolve()
    assert '.git' not in printed.parts


def test_workspace_ignores_itself_so_artifacts_never_reach_git_status(repo):
    run(WORKSPACE, repo / 'plan.md', cwd=repo)
    assert (repo / '.sdd' / '.gitignore').read_text() == '*\n'
    # The guard sits at the .sdd parent, not inside the per-plan directory,
    # so one guard covers every sibling plan's workspace.
    assert not (repo / '.sdd' / 'plan' / '.gitignore').exists()
    (repo / '.sdd' / 'plan' / 'task-1-brief.md').write_text('scratch')
    status = run('git', 'status', '--short', cwd=repo).stdout
    assert '.sdd' not in status


def test_workspace_leaves_a_committed_gitignore_alone(repo):
    """A repository may commit its own .sdd/.gitignore, for instance to keep
    progress ledgers under version control. Writing '*' on every run
    reverted that file in the working tree."""
    own = '*\n!.gitignore\n!*/\n!*/progress.md\n'
    (repo / '.sdd').mkdir()
    (repo / '.sdd' / '.gitignore').write_text(own)
    git('add', '.sdd/.gitignore', 'plan.md', cwd=repo)
    git('commit', '-qm', 'version the ledgers', cwd=repo)
    result = run(WORKSPACE, repo / 'plan.md', cwd=repo)
    assert result.returncode == 0
    assert (repo / '.sdd' / '.gitignore').read_text() == own
    status = run('git', 'status', '--porcelain', '--', '.sdd/.gitignore', cwd=repo)
    assert status.stdout == ''


def test_workspace_separates_two_plans_in_one_working_tree(repo):
    """The bug this change exists to fix: a flat workspace let a second plan
    read the first plan's ledger as its own progress and skip live tasks."""
    (repo / 'other.md').write_text(PLAN)
    first = Path(run(WORKSPACE, repo / 'plan.md', cwd=repo).stdout.strip())
    second = Path(run(WORKSPACE, repo / 'other.md', cwd=repo).stdout.strip())
    assert first.resolve() != second.resolve()
    (first / 'progress.md').write_text('Task 1: complete\n')
    assert not (second / 'progress.md').exists()


def test_workspace_is_stable_for_one_plan(repo):
    """Same plan, same directory — a resuming controller must find its ledger."""
    first = run(WORKSPACE, repo / 'plan.md', cwd=repo).stdout.strip()
    second = run(WORKSPACE, repo / 'plan.md', cwd=repo).stdout.strip()
    assert Path(first).resolve() == Path(second).resolve()


def test_workspace_is_named_from_the_plan_basename_alone(repo):
    """Real plans live at specs/plans/<id>-<name>.md, but every other workspace
    test passes a root-level plan.md — where stripping the directory is a no-op.
    A regression that kept the path components would resolve the workspace to
    .sdd/specs/plans/<id>-<name>/ and still pass all of them."""
    nested = repo / 'specs' / 'plans' / '22-sdd-hardening.md'
    nested.parent.mkdir(parents=True)
    nested.write_text(PLAN)
    # Relative, the form a controller running from the repo root actually
    # types: an absolute path would fail a path-leaking bug for the wrong
    # reason (a doubled absolute path), not on the slug.
    result = run(WORKSPACE, 'specs/plans/22-sdd-hardening.md', cwd=repo)
    assert result.returncode == 0
    printed = Path(result.stdout.strip())
    assert printed.resolve() == (repo / '.sdd' / '22-sdd-hardening').resolve()
    # Asserted separately because this is the half that fails when the
    # directory components survive into the workspace name.
    assert printed.resolve().parent == (repo / '.sdd').resolve()


@pytest.mark.parametrize(
    'argv, message',
    [
        ([], 'usage: sdd-workspace'),
        (['plan.md', 'extra'], 'usage: sdd-workspace'),
        (['nosuch.md'], 'no such plan file'),
        # A directory reaches the same rejection as a missing file: [ -f ]
        # is false for both. This is the case that makes the slug guard for
        # '.' unreachable, and it is the behavior worth pinning — a caller
        # who passes a directory must not get a workspace named after it.
        (['.'], 'no such plan file'),
    ],
)
def test_workspace_rejects_bad_arguments(repo, argv, message):
    result = run(WORKSPACE, *argv, cwd=repo)
    assert result.returncode == 2
    assert message in result.stderr


def test_workspace_refuses_outside_a_working_tree_and_writes_nothing(tmp_path):
    (tmp_path / 'plan.md').write_text(PLAN)
    result = run(WORKSPACE, 'plan.md', cwd=tmp_path, env=outside_env(tmp_path))
    assert result.returncode == 2
    assert NEW_PROJECT in result.stderr
    assert not (tmp_path / '.sdd').exists()


# ── task-brief ───────────────────────────────────────────────────────────


def test_task_brief_prepends_global_constraints(repo):
    out = repo / 'brief.md'
    result = run(TASK_BRIEF, repo / 'plan.md', 1, out, cwd=repo)
    assert result.returncode == 0
    body = out.read_text()
    assert body.index('## Global Constraints') < body.index('### Task 1')
    assert 'Single quotes over double.' in body


def test_task_brief_keeps_global_constraints_subsections(repo):
    """Global Constraints may hold ### subsections: only a heading at its own
    level or shallower ends it. An any-heading terminator kept the first four
    lines of a real plan's section and dropped all seven subsections from
    every brief. The second subsection carries two more
    checks: the fenced '## 4. Design' before it must not end the section,
    and the first subsection's title, which also says 'Global Constraints',
    must not restart the section at the deeper level."""
    (repo / 'subsectioned.md').write_text(SUBSECTIONED_PLAN)
    out = repo / 'brief.md'
    result = run(TASK_BRIEF, repo / 'subsectioned.md', 1, out, cwd=repo)
    assert result.returncode == 0
    body = out.read_text()
    assert '### Global Constraints from the spec, verbatim' in body
    assert 'Window size is 128 tokens.' in body
    assert '### Project rules' in body
    assert 'Single quotes over double.' in body
    # A same-level sibling ends the section, so the plan-wide ## sections
    # after it stay out. Without these, a terminator that never fired would pass.
    assert 'Worktree path' not in body
    assert 'Confirm the workspace' not in body
    assert body.count('### Task 1') == 1
    assert body.index('Single quotes over double.') < body.index('### Task 1')


def test_task_brief_ends_flat_global_constraints_at_a_deeper_task_heading(repo):
    """The writing-plans template puts '### Task 1' directly under a flat
    '## Global Constraints'. A level-only terminator would run the section
    through every task into each brief, so any Task heading also ends it.
    Task 2's brief is the sharp case: Task 1 must be absent, and Task 2 must
    appear once, not once from the section and again as the task itself."""
    out = repo / 'brief.md'
    result = run(TASK_BRIEF, repo / 'plan.md', 2, out, cwd=repo)
    assert result.returncode == 0
    body = out.read_text()
    assert 'Single quotes over double.' in body
    assert '### Task 1' not in body
    assert body.count('### Task 2') == 1


def test_task_brief_keeps_a_fenced_task_heading_as_content(repo):
    """A ```-fenced '### Task 99' is example text, not a section boundary.
    If fence tracking breaks, Task 1's brief is truncated mid-step."""
    out = repo / 'brief.md'
    run(TASK_BRIEF, repo / 'plan.md', 1, out, cwd=repo)
    body = out.read_text()
    assert 'Task 99' in body
    assert '### Task 2' not in body


def test_task_brief_keeps_a_deeper_sub_heading_as_content(repo):
    """A '#### Sub-step' under a '### Task' is content: only a heading at the
    task's own level or shallower ends the section. Unlike the fenced
    '### Task 99', this exercises the heading-level comparison itself, not
    the fence tracker. The sub-heading's body is asserted alongside the
    heading and the next task's boundary: a truncation that printed the
    sub-heading and stopped there would satisfy the other two on its own."""
    out = repo / 'brief.md'
    run(TASK_BRIEF, repo / 'plan.md', 1, out, cwd=repo)
    body = out.read_text()
    assert '#### Sub-step detail' in body
    assert "A heading deeper than the task's own" in body
    assert '### Task 2' not in body


def test_task_brief_excludes_trailing_plan_sections(repo):
    """The last task must not absorb '## Verification' and everything after it.

    Also asserts Task 2's own body (not just its heading) survived: a
    regression that truncated the brief right after printing the heading
    would otherwise leave this test green. Not hypothetical — task-brief
    truncated a real 234-line brief to 70 lines earlier during this plan's
    execution, because a fence nested inside another fence closed the outer
    fence early.
    """
    out = repo / 'brief.md'
    run(TASK_BRIEF, repo / 'plan.md', 2, out, cwd=repo)
    body = out.read_text()
    assert '### Task 2: Second thing' in body
    assert 'Step 1: other' in body
    assert 'must not leak' not in body


def test_task_brief_ends_at_a_same_level_heading_that_is_not_a_task(repo):
    """'### Notes' sits at Task 2's own level but is not a Task heading. Only the
    `<=` in task-brief's heading-level test ends the section there: with `<` the
    heading and its text leak into the brief, and nothing else in this suite
    notices, because '## Verification' is shallower and ends it either way."""
    out = repo / 'brief.md'
    run(TASK_BRIEF, repo / 'plan.md', 2, out, cwd=repo)
    body = out.read_text()
    assert 'Step 1: other' in body
    assert '### Notes' not in body
    assert 'still ends Task 2' not in body


def test_task_brief_exits_3_on_a_missing_task(repo):
    result = run(TASK_BRIEF, repo / 'plan.md', 42, repo / 'brief.md', cwd=repo)
    assert result.returncode == 3
    assert 'task 42 not found' in result.stderr


def test_task_brief_exits_2_on_bad_arguments(repo):
    assert run(TASK_BRIEF, repo / 'plan.md', cwd=repo).returncode == 2
    missing = run(TASK_BRIEF, repo / 'nope.md', 1, repo / 'b.md', cwd=repo)
    assert missing.returncode == 2
    assert 'no such plan file' in missing.stderr


def test_task_brief_exits_2_on_too_many_arguments(repo):
    """The other half of the arity guard: a fourth argument is a caller bug,
    not something to silently drop on the way to a default OUTFILE."""
    result = run(TASK_BRIEF, repo / 'plan.md', 1, repo / 'b.md', 'extra', cwd=repo)
    assert result.returncode == 2
    assert 'usage: task-brief' in result.stderr


def test_task_brief_writes_to_and_prints_the_default_workspace_path(repo):
    """No OUTFILE given — the production path every real invocation takes,
    and the only place task-brief actually calls sdd-workspace. Untested
    until now: all other task-brief tests pass an explicit OUTFILE."""
    result = run(TASK_BRIEF, repo / 'plan.md', 2, cwd=repo)
    assert result.returncode == 0

    match = re.match(r'^wrote (.+): \d', result.stdout.strip())
    assert match, f'unexpected stdout: {result.stdout!r}'
    printed = Path(match.group(1))
    expected = repo / '.sdd' / 'plan' / 'task-2-brief.md'
    assert printed.resolve() == expected.resolve()

    body = expected.resolve().read_text()
    assert '### Task 2: Second thing' in body
    assert 'Step 1: other' in body

    assert (repo / '.sdd' / '.gitignore').read_text() == '*\n'


IDS_PLAN = """\
# Ids Plan

### Task 2: Two

Body of 2.

### Task 2.1: Two point one

Body of 2.1.

### Task 6: Six

Body of 6.

### Task 6b: Six b

Body of 6b.

### Task A1: A one

Body of A1.

### Task 7: Seven

Body of 7.

#### Task 7a: Seven a

Body of 7a.

#### Task 7b: Seven b

Body of 7b.
"""

TAREA_PLAN = """\
# Tarea Plan

### Tarea 1: Uno

Cuerpo.
"""

LETTER_GC_PLAN = """\
# Letter Plan

## Global Constraints

- Rule X.

### Task A1: First

Body of A1.

### Task A2: Second

Body of A2.
"""

# Line 9 opens a fence inside Task 2 that never closes.
UNCLOSED_PLAN = """\
# Unclosed Plan

### Task 1: First

Body of 1.

### Task 2: Second

```bash
echo open

### Task 3: Third

Body of 3.
"""

# Line 11, the last line, opens a fence that hides no task heading.
STRAY_PLAN = """\
# Stray Plan

### Task 1: First

Body of 1.

### Task 2: Second

Body of 2.

```
"""


def brief(repo, name, text, n, out=None):
    '''Write text to repo/name and run task-brief on it, with out as OUTFILE when given.'''
    (repo / name).write_text(text)
    return run(TASK_BRIEF, repo / name, n, *([out] if out else []), cwd=repo)


@pytest.mark.parametrize('n, own, other', [('2', 'Body of 2.', 'Task 2.1'), ('6', 'Body of 6.', 'Task 6b')])
def test_task_brief_does_not_take_a_same_level_task_whose_id_extends_the_number(repo, n, own, other):
    out = repo / 'brief.md'
    result = brief(repo, 'ids.md', IDS_PLAN, n, out)
    assert result.returncode == 0, result.stderr
    assert own in out.read_text()
    assert other not in out.read_text()


@pytest.mark.parametrize('n', ['A1', '6b', '2.1'])
def test_task_brief_finds_every_id_form(repo, n):
    out = repo / 'brief.md'
    result = brief(repo, 'ids.md', IDS_PLAN, n, out)
    assert result.returncode == 0, result.stderr
    body = out.read_text()
    assert f'Body of {n}.' in body
    assert body.count('### Task') == 1


def test_task_brief_reads_the_task_number_as_a_string_not_a_regex(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'ids.md', IDS_PLAN, '6.', out)
    assert result.returncode == 3
    assert 'task 6. not found' in result.stderr
    assert not out.exists()


def test_task_brief_keeps_a_deeper_sub_task_in_its_brief(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'ids.md', IDS_PLAN, '7', out)
    assert result.returncode == 0, result.stderr
    assert '#### Task 7a: Seven a' in out.read_text()
    assert 'Body of 7a.' in out.read_text()
    assert 'Body of 7b.' in out.read_text()


def test_task_brief_lists_headings_shaped_like_tasks_when_none_say_task(repo):
    result = brief(repo, 'tarea.md', TAREA_PLAN, '1', repo / 'brief.md')
    assert result.returncode == 3
    assert '  ### Tarea 1: Uno' in result.stderr
    assert result.stderr.index('no task headings found') < result.stderr.index('task 1 not found')


def test_task_brief_ends_global_constraints_at_a_letter_first_task_heading(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'letter.md', LETTER_GC_PLAN, 'A2', out)
    assert result.returncode == 0, result.stderr
    body = out.read_text()
    assert 'Rule X.' in body
    assert 'Body of A1.' not in body
    assert body.count('### Task A2') == 1


def test_task_brief_refuses_a_task_that_an_unclosed_fence_runs_past(repo):
    stale = repo / '.sdd' / 'unclosed' / 'task-2-brief.md'
    stale.parent.mkdir(parents=True)
    stale.write_text('stale brief\n')
    result = brief(repo, 'unclosed.md', UNCLOSED_PLAN, '2')
    assert result.returncode == 4
    assert 'the code fence opened at line 9 of' in result.stderr
    assert 'close that fence in the plan and rerun' in result.stderr
    assert not stale.exists()
    assert 'wrote' not in result.stdout


def test_task_brief_names_an_unclosed_fence_that_hides_the_requested_task(repo):
    result = brief(repo, 'unclosed.md', UNCLOSED_PLAN, '3', repo / 'brief.md')
    assert result.returncode == 3
    assert 'line 9' in result.stderr
    assert result.stderr.index('never closes') < result.stderr.index('task 3 not found')


def test_task_brief_is_unaffected_by_an_unclosed_fence_after_the_task(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'unclosed.md', UNCLOSED_PLAN, '1', out)
    assert result.returncode == 0, result.stderr
    assert 'never closes' not in result.stderr
    assert 'Body of 1.' in out.read_text()


def test_task_brief_warns_on_a_stray_fence_that_hides_no_task(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'stray.md', STRAY_PLAN, '2', out)
    assert result.returncode == 0, result.stderr
    assert 'warning: the code fence opened at line 11 of' in result.stderr
    assert 'it hides no Task heading, so this brief is complete' in result.stderr
    assert 'Body of 2.' in out.read_text()


# ── review-package ───────────────────────────────────────────────────────


OUTLINE_PLAN = '''# Plan

## Outline

Slice A, then slice B.

**Scope:** only the brief script.

## Open for plan review

Questions for the owner.

## Global Constraints

- Single quotes over double.

### Task 1: First

Body of 1.
'''

NO_OUTLINE_PLAN = '''# Plan

## Global Constraints

- Single quotes over double.

### Task 1: First

Body of 1.
'''

FENCED_OUTLINE_PLAN = '''# Plan

## Outline

Before the fence.

```text
## Not a heading
```

After the fence.

## Global Constraints

- Single quotes over double.

### Task 1: First

Body of 1.
'''


def test_task_brief_prepends_outline(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'outlined.md', OUTLINE_PLAN, 1, out)
    assert result.returncode == 0
    body = out.read_text()
    assert body.startswith('## Outline')
    assert '**Scope:** only the brief script.' in body
    assert 'Open for plan review' not in body
    assert body.index('## Outline') < body.index('## Global Constraints') < body.index('### Task 1')


def test_task_brief_without_outline_unchanged(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'plain.md', NO_OUTLINE_PLAN, 1, out)
    assert result.returncode == 0
    # The bytes task-brief wrote at 9b7bf7e: Global Constraints, blank line, task.
    assert out.read_text() == (
        '## Global Constraints\n\n- Single quotes over double.\n\n'
        '### Task 1: First\n\nBody of 1.\n'
    )


def test_task_brief_outline_fence(repo):
    out = repo / 'brief.md'
    result = brief(repo, 'fenced.md', FENCED_OUTLINE_PLAN, 1, out)
    assert result.returncode == 0
    body = out.read_text()
    assert '## Not a heading' in body
    assert 'After the fence.' in body
    assert body.index('After the fence.') < body.index('## Global Constraints')


def test_task_brief_outline_without_global_constraints(repo):
    out = repo / 'brief.md'
    plan = '# Plan\n\n## Outline\n\nSlice A.\n\n### Task 1: First\n\nBody of 1.\n\n### Task 2: Second\n\nBody of 2.\n'
    result = brief(repo, 'outline-only.md', plan, 1, out)
    assert result.returncode == 0
    assert out.read_text() == '## Outline\n\nSlice A.\n\n### Task 1: First\n\nBody of 1.\n'
    assert 'Body of 2.' not in out.read_text()


def test_task_brief_keeps_outline_subsections(repo):
    out = repo / 'brief.md'
    plan = (
        '# Plan\n\n## Outline\n\n### Slice A\n\nDetail A.\n\n### Slice B\n\nDetail B.\n\n'
        '## Global Constraints\n\n- Rule.\n\n### Task 1: First\n\nBody of 1.\n'
    )
    result = brief(repo, 'subs.md', plan, 1, out)
    assert result.returncode == 0
    body = out.read_text()
    assert 'Detail A.' in body and 'Detail B.' in body
    assert body.index('Detail B.') < body.index('## Global Constraints')


def test_task_brief_outline_longer_fence_holds_a_short_fence(repo):
    out = repo / 'brief.md'
    plan = (
        '# Plan\n\n## Outline\n\n````text\n```\n## Inner heading\n```\n````\n\nAfter.\n\n'
        '## Global Constraints\n\n- Rule.\n\n### Task 1: First\n\nBody of 1.\n'
    )
    result = brief(repo, 'longfence.md', plan, 1, out)
    assert result.returncode == 0
    body = out.read_text()
    assert '## Inner heading' in body
    assert 'After.' in body


def test_task_brief_ignores_deeper_outline_heading(repo):
    out = repo / 'brief.md'
    plan = (
        '# Plan\n\n## Global Constraints\n\n- Rule.\n\n### Task 1: First\n\nBody of 1.\n\n'
        '#### Outline\n\nNot the plan outline.\n\n### Task 2: Second\n\nBody of 2.\n'
    )
    result = brief(repo, 'deeper.md', plan, 2, out)
    assert result.returncode == 0
    assert out.read_text() == '## Global Constraints\n\n- Rule.\n\n### Task 2: Second\n\nBody of 2.\n'


def test_task_brief_takes_only_the_first_outline(repo):
    out = repo / 'brief.md'
    plan = (
        '# Plan\n\n## Outline\n\nFirst outline.\n\n## Global Constraints\n\n- Rule.\n\n'
        '## Outline\n\nSecond outline.\n\n### Task 1: First\n\nBody of 1.\n'
    )
    result = brief(repo, 'twice.md', plan, 1, out)
    assert result.returncode == 0
    body = out.read_text()
    assert 'First outline.' in body
    assert 'Second outline.' not in body


def test_review_package_carries_commits_stat_and_diff(repo):
    (repo / 'a.txt').write_text('one\n')
    git('add', 'a.txt', 'plan.md', cwd=repo)
    git('commit', '-qm', 'first', cwd=repo)
    (repo / 'a.txt').write_text('one\ntwo\n')
    git('add', 'a.txt', cwd=repo)
    git('commit', '-qm', 'second', cwd=repo)

    out = repo / 'package.diff'
    result = run(REVIEW_PACKAGE, repo / 'plan.md', 'HEAD~1', 'HEAD', out, cwd=repo)
    assert result.returncode == 0
    assert '1 commit(s)' in result.stdout
    body = out.read_text()
    for heading in ('# Review package:', '## Commits', '## Files changed', '## Diff'):
        assert heading in body
    assert 'second' in body
    assert '+two' in body
    assert 'first' not in body.split('## Commits')[1].split('## Files changed')[0]


def test_review_package_rejects_an_unresolvable_revision(repo):
    (repo / 'a.txt').write_text('one\n')
    git('add', 'a.txt', 'plan.md', cwd=repo)
    git('commit', '-qm', 'first', cwd=repo)
    result = run(REVIEW_PACKAGE, repo / 'plan.md', 'nosuchrev', 'HEAD', repo / 'p.diff', cwd=repo)
    assert result.returncode == 2
    assert 'bad BASE' in result.stderr


def test_review_package_rejects_an_unresolvable_head(repo):
    """BASE and HEAD are verified separately and report separately: a valid
    BASE must not excuse an unresolvable HEAD."""
    (repo / 'a.txt').write_text('one\n')
    git('add', 'a.txt', 'plan.md', cwd=repo)
    git('commit', '-qm', 'first', cwd=repo)
    result = run(REVIEW_PACKAGE, repo / 'plan.md', 'HEAD', 'nosuchrev', repo / 'p.diff', cwd=repo)
    assert result.returncode == 2
    assert 'bad HEAD' in result.stderr


def test_review_package_writes_to_and_prints_the_default_workspace_path(repo):
    """No OUTFILE given — the production path every real invocation takes,
    and the only place review-package actually calls sdd-workspace. Untested
    until now: the other review-package tests pass an explicit OUTFILE."""
    (repo / 'a.txt').write_text('one\n')
    git('add', 'a.txt', 'plan.md', cwd=repo)
    git('commit', '-qm', 'first', cwd=repo)
    (repo / 'a.txt').write_text('one\ntwo\n')
    git('add', 'a.txt', cwd=repo)
    git('commit', '-qm', 'second', cwd=repo)

    shortbase = run('git', 'rev-parse', '--short', 'HEAD~1', cwd=repo).stdout.strip()
    shorthead = run('git', 'rev-parse', '--short', 'HEAD', cwd=repo).stdout.strip()

    result = run(REVIEW_PACKAGE, repo / 'plan.md', 'HEAD~1', 'HEAD', cwd=repo)
    assert result.returncode == 0

    match = re.match(r'^wrote (.+): \d', result.stdout.strip())
    assert match, f'unexpected stdout: {result.stdout!r}'
    printed = Path(match.group(1))
    expected = repo / '.sdd' / 'plan' / f'review-{shortbase}..{shorthead}.diff'
    assert printed.resolve() == expected.resolve()

    body = expected.resolve().read_text()
    assert '## Diff' in body
    assert 'second' in body

    assert (repo / '.sdd' / '.gitignore').read_text() == '*\n'


def test_review_package_rejects_a_missing_plan_file(repo):
    """PLAN_FILE is argument 1. A caller still passing the old
    BASE HEAD OUTFILE form must fail loudly, not write a package into the
    wrong plan's workspace."""
    (repo / 'a.txt').write_text('one\n')
    git('add', 'a.txt', 'plan.md', cwd=repo)
    git('commit', '-qm', 'first', cwd=repo)
    result = run(REVIEW_PACKAGE, 'HEAD', 'HEAD', repo / 'p.diff', cwd=repo)
    assert result.returncode == 2
    assert 'no such plan file' in result.stderr


def test_review_package_refuses_a_repository_with_no_commit(repo):
    out = repo / 'p.diff'
    result = run(REVIEW_PACKAGE, repo / 'plan.md', 'HEAD', 'HEAD', out, cwd=repo)
    assert result.returncode == 2
    assert NEW_PROJECT in result.stderr
    assert 'bad BASE' not in result.stderr
    assert not out.exists()


def test_review_package_rejects_an_empty_range(repo):
    """BASE == HEAD passes the ancestry guard (a commit is its own ancestor),
    so only the count guard stands between it and a "0 commit(s)" package a
    reviewer could pass as clean work."""
    (repo / 'a.txt').write_text('one\n')
    git('add', 'a.txt', 'plan.md', cwd=repo)
    git('commit', '-qm', 'first', cwd=repo)
    out = repo / 'p.diff'
    result = run(REVIEW_PACKAGE, repo / 'plan.md', 'HEAD', 'HEAD', out, cwd=repo)
    assert result.returncode == 3
    assert 'empty commit range' in result.stderr
    assert not out.exists()


@pytest.mark.parametrize(
    'base, head',
    [
        # BASE on a sibling branch: HEAD is a commit past the fork point, so
        # the range is non-empty and only the ancestry guard can fire. The
        # package would show the sibling's file as a phantom deletion.
        ('sibling', 'HEAD'),
        # BASE and HEAD swapped, the audit's case.
        ('HEAD', 'HEAD~1'),
    ],
)
def test_review_package_rejects_a_base_that_is_not_an_ancestor(repo, base, head):
    (repo / 'a.txt').write_text('one\n')
    git('add', 'a.txt', 'plan.md', cwd=repo)
    git('commit', '-qm', 'first', cwd=repo)
    git('checkout', '-qb', 'sibling', cwd=repo)
    (repo / 'sibling.txt').write_text('only on the sibling\n')
    git('add', 'sibling.txt', cwd=repo)
    git('commit', '-qm', 'sibling work', cwd=repo)
    git('checkout', '-q', '-', cwd=repo)
    (repo / 'a.txt').write_text('one\ntwo\n')
    git('add', 'a.txt', cwd=repo)
    git('commit', '-qm', 'second', cwd=repo)
    out = repo / 'p.diff'
    result = run(REVIEW_PACKAGE, repo / 'plan.md', base, head, out, cwd=repo)
    assert result.returncode == 3
    assert 'not a descendant' in result.stderr
    assert not out.exists()


OK_CMD = ['sh', '-c', 'echo "Ran 3 tests"; echo OK']


@pytest.fixture
def committed(repo):
    '''The demo repo with plan.md committed, so HEAD resolves.'''
    git('add', 'plan.md', cwd=repo)
    git('commit', '-qm', 'plan', cwd=repo)
    return repo


def run_file(repo, name):
    return repo / '.sdd' / 'plan' / name


def test_test_run_records_a_passing_run(committed):
    result = run(TEST_RUN, 'plan.md', 1, '--', *OK_CMD, cwd=committed)
    assert result.returncode == 0, result.stderr
    sha = git('rev-parse', 'HEAD', cwd=committed).stdout.strip()
    path = run_file(committed, 'task-1-tests.log')
    assert path.read_text().splitlines() == [
        'test-run: Task 1, run 1',
        'command: sh -c \'echo "Ran 3 tests"; echo OK\'',
        f'head: {sha}',
        'tree: clean',
        'exit: 0',
        '--- output ---',
        'Ran 3 tests',
        'OK',
    ]
    out = result.stdout.splitlines()
    assert out[:-1] == ['Ran 3 tests', 'OK']
    assert Path(out[-1].removeprefix('run: ')).resolve() == path.resolve()


def test_test_run_keeps_a_failing_run_and_exits_with_its_status(committed):
    result = run(TEST_RUN, 'plan.md', 2, '--', 'sh', '-c', 'echo "1 failed"; exit 3', cwd=committed)
    assert result.returncode == 3
    lines = run_file(committed, 'task-2-tests.log').read_text().splitlines()
    assert lines[4] == 'exit: 3'
    assert lines[6:] == ['1 failed']
    assert result.stdout.splitlines()[-1].startswith('run: ')


def test_test_run_writes_a_new_file_for_each_run(committed):
    run(TEST_RUN, 'plan.md', 1, '--', 'sh', '-c', 'echo first; exit 1', cwd=committed)
    first = run_file(committed, 'task-1-tests.log').read_bytes()
    result = run(TEST_RUN, 'plan.md', 1, '--', 'sh', '-c', 'echo second', cwd=committed)
    assert result.returncode == 0, result.stderr
    assert run_file(committed, 'task-1-tests.log').read_bytes() == first
    second = run_file(committed, 'task-1-tests-2.log').read_text().splitlines()
    assert second[0] == 'test-run: Task 1, run 2'
    assert second[6:] == ['second']


def test_test_run_records_an_empty_output(committed):
    result = run(TEST_RUN, 'plan.md', 1, '--', 'true', cwd=committed)
    assert result.returncode == 0, result.stderr
    lines = run_file(committed, 'task-1-tests.log').read_text().splitlines()
    assert lines[1] == 'command: true'
    assert lines[5:] == ['--- output ---']
    assert len(result.stdout.splitlines()) == 1


def test_test_run_ends_stdout_with_the_run_line_when_the_output_has_no_final_newline(committed):
    result = run(TEST_RUN, 'plan.md', 1, '--', 'sh', '-c', 'printf "no newline"', cwd=committed)
    assert result.returncode == 0, result.stderr
    out = result.stdout.splitlines()
    assert out[:-1] == ['no newline']
    assert out[-1].startswith('run: ')
    assert run_file(committed, 'task-1-tests.log').read_text().splitlines()[6:] == ['no newline']


def test_test_run_marks_a_dirty_tree(committed):
    (committed / 'scratch.txt').write_text('x\n')
    result = run(TEST_RUN, 'plan.md', 1, '--', 'true', cwd=committed)
    assert result.returncode == 0, result.stderr
    lines = run_file(committed, 'task-1-tests.log').read_text().splitlines()
    assert lines[3] == 'tree: dirty, changed or untracked paths: 1'


def test_test_run_marks_untracked_files_whatever_the_git_config_says(committed):
    git('config', 'status.showUntrackedFiles', 'no', cwd=committed)
    (committed / 'scratch.txt').write_text('x\n')
    result = run(TEST_RUN, 'plan.md', 1, '--', 'true', cwd=committed)
    assert result.returncode == 0, result.stderr
    lines = run_file(committed, 'task-1-tests.log').read_text().splitlines()
    assert lines[3] == 'tree: dirty, changed or untracked paths: 1'


def test_test_run_records_a_command_that_cannot_start(committed):
    result = run(TEST_RUN, 'plan.md', 1, '--', 'no-such-command-plan84', cwd=committed)
    assert result.returncode == 127
    text = run_file(committed, 'task-1-tests.log').read_text()
    assert 'exit: 127' in text.splitlines()
    assert 'no-such-command-plan84' in text.split('--- output ---\n', 1)[1]


def test_test_run_leaves_no_temporary_file_after_a_finished_run(committed):
    result = run(TEST_RUN, 'plan.md', 1, '--', 'sh', '-c', 'echo done; exit 1', cwd=committed)
    assert result.returncode == 1
    assert sorted(p.name for p in run_file(committed, '').iterdir()) == ['task-1-tests.log']


KILL_WAIT_SECONDS = 10


def test_test_run_keeps_a_killed_runs_partial_output_in_the_workspace(committed):
    # A tool timeout kills the whole process group, test-run included. No run
    # file is written then, so the output so far must stay in the temporary file.
    proc = subprocess.Popen(
        [str(TEST_RUN), 'plan.md', '1', '--', 'sh', '-c', 'echo partial-line; sleep 30'],
        cwd=committed, env=GIT_ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    workspace = run_file(committed, '')
    deadline = time.monotonic() + KILL_WAIT_SECONDS
    while time.monotonic() < deadline:
        if any('partial-line' in p.read_text() for p in workspace.glob('test-run.*')):
            break
        time.sleep(0.05)
    else:
        os.killpg(proc.pid, signal.SIGKILL)
        pytest.fail('the command never wrote its first line')
    os.killpg(proc.pid, signal.SIGTERM)
    proc.wait(timeout=KILL_WAIT_SECONDS)
    assert not list(workspace.glob('task-1-tests*.log'))
    left = list(workspace.glob('test-run.*'))
    assert [p.read_text() for p in left] == ['partial-line\n']


@pytest.mark.parametrize('task', ['6b', '2.1', 'A1'])
def test_test_run_accepts_letter_and_dotted_task_ids(committed, task):
    result = run(TEST_RUN, 'plan.md', task, '--', 'true', cwd=committed)
    assert result.returncode == 0, result.stderr
    assert run_file(committed, f'task-{task}-tests.log').is_file()


@pytest.mark.parametrize('task', ['../x', 'a/b', 'x', '.1', '1.', ''])
def test_test_run_refuses_a_task_number_that_is_not_an_id(committed, task):
    result = run(TEST_RUN, 'plan.md', task, '--', 'sh', '-c', 'touch ran', cwd=committed)
    assert result.returncode == 2
    assert 'test-run: bad task number' in result.stderr
    assert not (committed / 'ran').exists()
    assert not (committed / '.sdd').exists()


def test_test_run_refuses_a_repository_with_no_commit(repo):
    result = run(TEST_RUN, 'plan.md', 1, '--', 'sh', '-c', 'touch ran', cwd=repo)
    assert result.returncode == 2
    assert NEW_PROJECT in result.stderr
    assert not (repo / 'ran').exists()
    assert not (repo / '.sdd').exists()


@pytest.mark.parametrize('argv', [
    [], ['plan.md'], ['plan.md', 1], ['plan.md', 1, '--'], ['plan.md', 1, 'x', 'true'],
])
def test_test_run_rejects_bad_arguments(committed, argv):
    result = run(TEST_RUN, *argv, cwd=committed)
    assert result.returncode == 2
    assert 'usage: test-run PLAN_FILE TASK_NUMBER -- TEST_COMMAND [ARGS...]' in result.stderr


def test_test_run_refuses_while_a_mutant_is_applied(committed):
    run_file(committed, '').mkdir(parents=True)
    run_file(committed, 'mutant-active').write_text('task-1-mutant-1.patch\n')
    result = run(TEST_RUN, 'plan.md', 1, '--', 'sh', '-c', 'touch ran', cwd=committed)
    assert result.returncode == 2
    assert 'mutant-active' in result.stderr
    assert not (committed / 'ran').exists()
    assert not run_file(committed, 'task-1-tests.log').exists()


# ── mutant-run ───────────────────────────────────────────────────────────

MUTANT_RUN = SCRIPTS / 'mutant-run'
PY_ENV = {**GIT_ENV, 'PYTHONDONTWRITEBYTECODE': '1'}
PYTEST = [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'test_calc.py']
SLOW = ['sh', '-c', 'grep -q "a - b" calc.py && sleep 30; exit 0']

CALC = 'def add(a, b):\n    return a + b\n\n\ndef neg(a):\n    return -a\n'
TEST_CALC = '''from calc import add, neg


def test_add_small():
    assert add(1, 2) == 3


def test_add_large():
    assert add(100, 200) == 300


def test_neg():
    assert neg(2) == -2
'''

# Each mutant is (old, new) for make_mutant.
A = ('return a + b', 'return a - b')  # both add tests fail
M = ('return a + b', 'return a * b')  # both add tests fail
S = ('return -a', 'return -abs(a)')  # survives
X = ('return a + b', 'return a +')  # a syntax error: pytest exits 2 at collection
W = ('return -a', 'return a')  # test_neg fails; another line than A, M and X edit


@pytest.fixture
def calc(committed):
    '''The committed demo repo with a small module and its tests committed.'''
    (committed / 'calc.py').write_text(CALC)
    (committed / 'test_calc.py').write_text(TEST_CALC)
    git('add', 'calc.py', 'test_calc.py', cwd=committed)
    git('commit', '-qm', 'calc', cwd=committed)
    return committed


def make_mutant(repo, k, old, new, path='calc.py', task='1'):
    '''Write one mutant's patch to the plan's workspace and leave the tree clean.

    sdd-workspace runs first, so the workspace's self-ignoring .gitignore exists
    and the patch never shows in git status as an untracked file.'''
    made = run(WORKSPACE, 'plan.md', cwd=repo)
    assert made.returncode == 0, made.stderr
    target = repo / path
    target.write_text(target.read_text().replace(old, new))
    diff = git('diff', '--', path, cwd=repo).stdout
    assert diff
    git('checkout', '--', path, cwd=repo)
    patch = run_file(repo, f'task-{task}-mutant-{k}.patch')
    patch.write_text(diff)
    return patch


def mutant_lines(repo, name='task-1-mutants.log'):
    return run_file(repo, name).read_text().splitlines()


def mutant_line(lines, k):
    [line] = [x for x in lines if x.startswith(f'mutant {k}: ')]
    return line


def patch_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def head_sha(repo):
    return git('rev-parse', 'HEAD', cwd=repo).stdout.strip()


def no_mutant_run_file(repo):
    return not list(run_file(repo, '').glob('task-1-mutants*.log'))


def test_mutant_run_catches_a_mutant_and_names_its_failing_tests(calc):
    p1 = make_mutant(calc, 1, *A)
    make_mutant(calc, 2, *M)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    sha = head_sha(calc)
    path = run_file(calc, 'task-1-mutants.log')
    lines = mutant_lines(calc)
    assert [lines[0], lines[2], lines[3], lines[4], lines[5]] == [
        'mutant-run: Task 1, run 1',
        f'head: {sha}',
        f'base: {sha}',
        'tree: clean',
        'result: caught 2, survived 0, invalid 0',
    ]
    assert lines[1].startswith('command: ')
    head = f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: '
    line = mutant_line(lines, 1)
    assert line.startswith(head)
    assert set(line.removeprefix(head).split()) == {'test_calc::test_add_small', 'test_calc::test_add_large'}
    assert 'test test_calc::test_add_small: caught 1 2' in lines
    assert lines[6] == 'revert: none: no file outside the tests and the project config changed'
    assert result.stdout.splitlines()[-1] == 'run: ' + str(path)
    assert (calc / 'calc.py').read_text() == CALC
    assert not run_file(calc, 'mutant-active').exists()


def test_mutant_run_reports_a_survivor(calc):
    p1 = make_mutant(calc, 1, *S)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert 'result: caught 0, survived 1, invalid 0' in lines
    assert mutant_line(lines, 1) == f'mutant 1: SURVIVED exit 0 sha256 {patch_sha(p1)}'


def test_mutant_run_reads_a_catch_when_the_caller_sets_r_flags(calc):
    make_mutant(calc, 1, *A)
    env = {**PY_ENV, 'PYTEST_ADDOPTS': '-rs'}
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, '-rs', cwd=calc, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1).startswith('mutant 1: CAUGHT exit 1 ')


def test_mutant_run_marks_a_collection_error_invalid(calc):
    p1 = make_mutant(calc, 1, *X)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    line = mutant_line(mutant_lines(calc), 1)
    assert line == f'mutant 1: INVALID exit 2 sha256 {patch_sha(p1)} reason: exit status 2'


# A wrapper that turns every failed run into exit 1, as run_suites.py does.
WRAPPED_PYTEST = ['sh', '-c', '"$0" -m pytest -q -p no:cacheprovider test_calc.py || exit 1', sys.executable]
NO_CATCH = 'reason: no failed test in the JUnit report'


def test_mutant_run_never_reads_a_collection_error_as_a_catch(calc):
    p1 = make_mutant(calc, 1, *X)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *WRAPPED_PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1) == f'mutant 1: INVALID exit 1 sha256 {patch_sha(p1)} {NO_CATCH}'


def test_mutant_run_never_reads_an_internal_error_as_a_catch(calc):
    # A hook that raises during collection stops pytest with an internal error (exit 3).
    (calc / 'conftest.py').write_text(
        'from calc import add\n\n\ndef pytest_collection_modifyitems(items):\n    assert add(1, 2) == 3\n'
    )
    git('add', 'conftest.py', cwd=calc)
    git('commit', '-qm', 'hook', cwd=calc)
    p1 = make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *WRAPPED_PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1) == f'mutant 1: INVALID exit 1 sha256 {patch_sha(p1)} {NO_CATCH}'


def test_mutant_run_reads_a_fixture_setup_error_as_a_catch(calc):
    (calc / 'test_fixture.py').write_text(
        'import pytest\n\nfrom calc import add\n\n\n@pytest.fixture\ndef three():\n'
        '    assert add(1, 2) == 3\n    return 3\n\n\ndef test_three(three):\n    assert three == 3\n'
    )
    git('add', 'test_fixture.py', cwd=calc)
    git('commit', '-qm', 'fixture', cwd=calc)
    p1 = make_mutant(calc, 1, *A)
    cmd = [*PYTEST[:-1], 'test_fixture.py']
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    want = f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: test_fixture::test_three'
    assert mutant_line(mutant_lines(calc), 1) == want


def test_mutant_run_writes_no_bytecode_that_could_outlive_a_reverse(calc):
    # A timestamp .pyc is checked only by the source's whole-second mtime and
    # its size, so a mutant's bytecode written in the second of its reverse
    # would still run against the restored source.
    env = {k: v for k, v in GIT_ENV.items() if k not in ('PYTHONDONTWRITEBYTECODE', 'PYTHONPYCACHEPREFIX')}
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not list(calc.glob('**/__pycache__/calc*.pyc'))


# An unchecked-hash .pyc loads whatever the source says, so it hides a mutant
# with no timing involved, as a timestamp .pyc written in the mutant's second
# does. compileall writes it even under PYTHONDONTWRITEBYTECODE.
COMPILE_ARGS = '-m compileall -q --invalidation-mode unchecked-hash calc.py'
# A PYTHONPYCACHEPREFIX in the caller's shell would move every .pyc out of the
# __pycache__ these tests write to and look in.
PYCACHE_ENV = {k: v for k, v in PY_ENV.items() if k != 'PYTHONPYCACHEPREFIX'}


def ignore_pycache(repo):
    '''Commit a .gitignore for __pycache__/, as most Python repos have, so cached bytecode leaves the tree clean.'''
    (repo / '.gitignore').write_text('__pycache__/\n')
    git('add', '.gitignore', cwd=repo)
    git('commit', '-qm', 'ignore bytecode', cwd=repo)


def compile_unchecked(repo, env):
    made = run(sys.executable, *COMPILE_ARGS.split(), cwd=repo, env=env)
    assert made.returncode == 0, made.stdout + made.stderr


def test_mutant_run_never_loads_bytecode_cached_before_it_ran(calc):
    ignore_pycache(calc)
    make_mutant(calc, 1, *A)
    compile_unchecked(calc, PYCACHE_ENV)
    assert list(calc.glob('__pycache__/calc*.pyc'))
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PYCACHE_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1).startswith('mutant 1: CAUGHT exit 1 ')


def test_mutant_run_never_loads_mutant_bytecode_cached_before_its_baseline(calc):
    # A .pyc of a mutant that someone ran by hand, then reverted, would make
    # the baseline run the mutant, and the baseline would fail for no reason.
    ignore_pycache(calc)
    make_mutant(calc, 1, *A)
    (calc / 'calc.py').write_text(CALC.replace(*A))
    compile_unchecked(calc, PYCACHE_ENV)
    git('checkout', '--', 'calc.py', cwd=calc)
    assert list(calc.glob('__pycache__/calc*.pyc'))
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PYCACHE_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1).startswith('mutant 1: CAUGHT exit 1 ')


def test_mutant_run_never_loads_bytecode_cached_under_the_callers_prefix(calc, tmp_path_factory):
    prefix = tmp_path_factory.mktemp('pycache-prefix')
    env = {**PY_ENV, 'PYTHONPYCACHEPREFIX': str(prefix)}
    make_mutant(calc, 1, *A)
    compile_unchecked(calc, env)
    assert list(prefix.rglob('calc*.pyc'))
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1).startswith('mutant 1: CAUGHT exit 1 ')


def test_mutant_run_leaves_no_mutant_bytecode_that_its_command_writes(calc):
    ignore_pycache(calc)
    make_mutant(calc, 1, *A)
    cmd = ['sh', '-c', f'"$0" {COMPILE_ARGS} && "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PYCACHE_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1).startswith('mutant 1: CAUGHT exit 1 ')
    assert not list(calc.glob('__pycache__/calc*.pyc'))


def test_mutant_run_needs_a_failed_test_in_the_report_to_catch(calc):
    make_mutant(calc, 1, *A)
    cmd = ['sh', '-c', 'grep -q "a - b" calc.py && exit 1; exit 0']
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    line = mutant_line(mutant_lines(calc), 1)
    assert line.startswith('mutant 1: INVALID exit 1 ')
    assert line.endswith('reason: no failed test in the JUnit report')


def test_mutant_run_never_reads_an_earlier_mutants_report(calc):
    make_mutant(calc, 1, *A)
    make_mutant(calc, 2, *M)
    cmd = [
        'sh', '-c', 'grep -q "a \\* b" calc.py && exit 1; "$0" -m pytest -q -p no:cacheprovider test_calc.py',
        sys.executable,
    ]
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert mutant_line(lines, 1).startswith('mutant 1: CAUGHT exit 1 ')
    assert mutant_line(lines, 2).startswith('mutant 2: INVALID exit 1 ')
    assert mutant_line(lines, 2).endswith('reason: no failed test in the JUnit report')


@pytest.mark.parametrize('path', [
    'test_calc.py', 'calc_test.py', 'conftest.py', 'web/app.test.js', 'web/app.spec.ts',
    'tests/helper.py', 'test/helper.py', 'data/fixtures/rows.csv',
])
def test_mutant_run_never_applies_a_patch_that_touches_a_test_file(calc, path):
    if path == 'test_calc.py':
        old, new = '== 3', '== 4'
    else:
        (calc / path).parent.mkdir(parents=True, exist_ok=True)
        (calc / path).write_text('x = 1\n')
        git('add', path, cwd=calc)
        git('commit', '-qm', 'helper', cwd=calc)
        old, new = 'x = 1', 'x = 2'
    p1 = make_mutant(calc, 1, old, new, path=path)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc)
    want = f'mutant 1: INVALID exit - sha256 {patch_sha(p1)} reason: touches a test file: {path}'
    assert mutant_line(lines, 1) == want
    assert '--- output: mutant 1 ---' not in lines


def test_mutant_run_marks_a_patch_that_does_not_apply_invalid(calc):
    p1 = make_mutant(calc, 1, *A)
    (calc / 'calc.py').write_text(CALC.replace('return a + b', 'return b + a'))
    git('commit', '-qam', 'swap', cwd=calc)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    line = mutant_line(mutant_lines(calc), 1)
    assert line.endswith('exit - sha256 ' + patch_sha(p1) + ' reason: does not apply')


def test_mutant_run_refuses_a_dirty_tree(calc):
    make_mutant(calc, 1, *A)
    (calc / 'scratch.txt').write_text('x\n')
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', 'sh', '-c', 'touch ran', cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'scratch.txt' in result.stderr
    assert not (calc / 'ran').exists()
    assert no_mutant_run_file(calc)


def test_mutant_run_refuses_a_task_with_no_mutants(calc):
    p1 = make_mutant(calc, 1, *A)
    p1.rename(p1.with_name('task-1-mutant-1.patch.withdrawn'))
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'no mutants for task 1' in result.stderr
    assert no_mutant_run_file(calc)


def test_mutant_run_stops_when_a_mutant_is_already_in_head(calc):
    p1 = make_mutant(calc, 1, *A)
    git('apply', p1, cwd=calc)
    git('commit', '-qam', 'a mutant reaches a commit', cwd=calc)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'task-1-mutant-1.patch' in result.stderr
    assert no_mutant_run_file(calc)


def test_mutant_run_stops_on_a_failing_baseline_before_any_patch(calc):
    make_mutant(calc, 1, *A)
    cmd = ['sh', '-c', 'cat calc.py; exit 1']
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 3
    lines = mutant_lines(calc)
    assert lines[3] == f'base: {head_sha(calc)}'
    assert lines[5] == 'result: baseline failed, exit 1'
    assert lines[6] == '--- output: baseline ---'
    assert '--- mutants ---' not in lines
    assert '    return a + b' in lines[7:]
    assert not any('a - b' in x for x in lines)
    assert result.stdout.splitlines()[-1].startswith('run: ')


def test_mutant_run_runs_mutants_in_number_order(calc):
    make_mutant(calc, 10, *A)
    make_mutant(calc, 2, *M)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    numbers = [int(m.group(1)) for m in map(re.compile(r'mutant (\d+): ').match, mutant_lines(calc)) if m]
    assert numbers == [2, 10]


def test_mutant_run_refuses_a_mutant_number_that_is_not_an_integer(calc):
    p1 = make_mutant(calc, 1, *A)
    p1.with_name('task-1-mutant-x.patch').write_bytes(p1.read_bytes())
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'task-1-mutant-x.patch' in result.stderr
    assert no_mutant_run_file(calc)


def test_mutant_run_applies_patches_from_a_subdirectory(calc):
    (calc / 'sub').mkdir()
    make_mutant(calc, 1, *A)
    cmd = ['sh', '-c', 'cd .. && "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    result = run(MUTANT_RUN, '../plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc / 'sub', env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1).startswith('mutant 1: CAUGHT exit 1 ')


def test_mutant_run_ignores_untracked_files_its_command_leaves(calc):
    make_mutant(calc, 1, *A)
    make_mutant(calc, 2, *S)
    cmd = ['sh', '-c', 'date > out.txt; "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    assert 'result: caught 1, survived 1, invalid 0' in mutant_lines(calc)
    assert run('git', 'diff', '--quiet', 'HEAD', cwd=calc).returncode == 0
    assert (calc / 'calc.py').read_text() == CALC
    assert (calc / 'out.txt').exists()
    assert not run_file(calc, 'mutant-active').exists()


def test_mutant_run_writes_a_new_file_for_each_run(calc):
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    first = run_file(calc, 'task-1-mutants.log').read_bytes()
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert run_file(calc, 'task-1-mutants.log').read_bytes() == first
    assert mutant_lines(calc, 'task-1-mutants-2.log')[0] == 'mutant-run: Task 1, run 2'


# ── mutant-run --screen ──────────────────────────────────────────────────

def no_screen_file(repo):
    return not list(run_file(repo, '').glob('task-1-screen*.log'))


def test_mutant_run_screen_writes_a_screen_file(calc):
    p1 = make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert lines[0] == 'mutant-run: Task 1, screen 1'
    assert lines[5:8] == [
        'result: caught 1, survived 0, invalid 0',
        'screen: carried 0 of 1 from earlier runs',
        'revert: none: no file outside the tests and the project config changed',
    ]
    assert mutant_line(lines, 1).startswith(f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: ')
    assert no_mutant_run_file(calc)
    out = result.stdout.splitlines()
    assert out[:2] == ['result: caught 1, survived 0, invalid 0', 'screen: carried 0 of 1 from earlier runs']
    assert out[-1] == 'run: ' + str(run_file(calc, 'task-1-screen.log'))


def test_mutant_run_numbers_screens_and_full_runs_apart(calc):
    make_mutant(calc, 1, *A)
    for flags in ([], ['--screen'], ['--screen'], []):
        result = run(MUTANT_RUN, *flags, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
        assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_lines(calc, 'task-1-mutants.log')[0] == 'mutant-run: Task 1, run 1'
    assert mutant_lines(calc, 'task-1-screen.log')[0] == 'mutant-run: Task 1, screen 1'
    assert mutant_lines(calc, 'task-1-screen-2.log')[0] == 'mutant-run: Task 1, screen 2'
    assert mutant_lines(calc, 'task-1-mutants-2.log')[0] == 'mutant-run: Task 1, run 2'


def test_mutant_run_numbers_a_third_screen(calc):
    make_mutant(calc, 1, *A)
    for _ in range(3):
        result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
        assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_lines(calc, 'task-1-screen.log')[0] == 'mutant-run: Task 1, screen 1'
    assert mutant_lines(calc, 'task-1-screen-2.log')[0] == 'mutant-run: Task 1, screen 2'
    assert mutant_lines(calc, 'task-1-screen-3.log')[0] == 'mutant-run: Task 1, screen 3'
    assert no_mutant_run_file(calc)


def test_mutant_run_full_run_runs_every_patch_beside_a_screen(calc):
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert lines[0] == 'mutant-run: Task 1, run 1'
    assert mutant_line(lines, 1).startswith('mutant 1: CAUGHT exit 1 ')
    assert '--- output: mutant 1 ---' in lines
    assert not any(x.startswith('screen:') or ' carried: ' in x for x in lines)


def test_mutant_run_screen_stops_on_a_failing_baseline(calc):
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', 'sh', '-c', 'exit 1', cwd=calc, env=PY_ENV)
    assert result.returncode == 3
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert lines[0] == 'mutant-run: Task 1, screen 1'
    assert lines[5] == 'result: baseline failed, exit 1'
    assert lines[6] == '--- output: baseline ---'
    assert not any(x.startswith('screen:') for x in lines)


def test_mutant_run_screen_stops_when_a_mutant_is_already_in_head(calc):
    p1 = make_mutant(calc, 1, *A)
    git('apply', p1, cwd=calc)
    git('commit', '-qam', 'a mutant reaches a commit', cwd=calc)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'task-1-mutant-1.patch' in result.stderr
    assert no_screen_file(calc)


def test_mutant_run_screen_totals_every_patch_whether_or_not_it_caught(calc):
    make_mutant(calc, 1, *A)
    make_mutant(calc, 2, *S)
    make_mutant(calc, 3, *X)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert lines[5:7] == [
        'result: caught 1, survived 1, invalid 1',
        'screen: carried 0 of 3 from earlier runs',
    ]
    assert result.stdout.splitlines()[:2] == lines[5:7]


def test_mutant_run_screen_file_keeps_the_run_files_header_and_sections(calc):
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    sha = head_sha(calc)
    assert lines[1].startswith('command: ')
    assert lines[2:5] == [f'head: {sha}', f'base: {sha}', 'tree: clean']
    assert lines[8] == '--- mutants ---'
    sections = [x for x in lines if x.startswith('--- ')]
    assert sections == ['--- mutants ---', '--- tests ---', '--- output: baseline ---', '--- output: mutant 1 ---']
    assert 'test test_calc::test_add_small: caught 1' in lines


def test_mutant_run_screen_writes_an_output_section_only_for_a_mutant_that_ran(calc):
    make_mutant(calc, 1, *A)
    p2 = make_mutant(calc, 2, '== 3', '== 4', path='test_calc.py')
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 2) == f'mutant 2: INVALID exit - sha256 {patch_sha(p2)} reason: touches a test file: test_calc.py'
    assert '--- output: mutant 1 ---' in lines
    assert '--- output: mutant 2 ---' not in lines


def test_mutant_run_reads_a_screen_flag_only_as_its_first_argument(calc):
    make_mutant(calc, 1, *A)
    seen = run_file(calc, 'seen.txt')
    cmd = ['sh', '-c', 'echo "$2" >> "$1"; exec "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable, str(seen), '--screen']
    # The screen goes first: after a run that caught mutant 1, it would carry it.
    screen = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert screen.returncode == 0, screen.stdout + screen.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert lines[0] == 'mutant-run: Task 1, screen 1'
    assert lines[1].endswith(' --screen')
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    assert mutant_lines(calc, 'task-1-mutants.log')[0] == 'mutant-run: Task 1, run 1'
    # The baseline and mutant 1 run once in each call, and each gets the flag.
    assert seen.read_text().split() == ['--screen'] * 4


# ── mutant-run --screen: carried mutants ─────────────────────────────────
#
# A test in which a patch must run also has a witness, W, that an earlier run
# under the screen's command caught, so the screen must carry it.

def counting(repo):
    '''PYTEST behind a shell that appends a line to the workspace's applied.txt each time mutant A is applied.'''
    return ['sh', '-c', 'grep -q "a - b" calc.py && echo x >> "$1"; "$0" -m pytest -q -p no:cacheprovider test_calc.py',
            sys.executable, str(run_file(repo, 'applied.txt'))]


def carried(k, patch, name):
    '''The start of mutant k's line when the screen carries it from run file name.'''
    return f'mutant {k}: CAUGHT exit - sha256 {patch_sha(patch)} carried: {name} tests: '


def fake_run_file(repo, name, source, line):
    '''Write run file name: the header of run file source, then a mutants section that holds line alone.'''
    lines = mutant_lines(repo, source)
    header = lines[:lines.index('--- mutants ---')]
    run_file(repo, name).write_text('\n'.join([*header, '--- mutants ---', line]) + '\n')


def test_mutant_run_screen_carries_a_catch_from_a_full_run(calc):
    p1 = make_mutant(calc, 1, *A)
    cmd = counting(calc)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    tests = mutant_line(mutant_lines(calc), 1).split(' tests: ')[1]
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1) == f'mutant 1: CAUGHT exit - sha256 {patch_sha(p1)} carried: task-1-mutants.log tests: {tests}'
    assert 'screen: carried 1 of 1 from earlier runs' in lines
    assert '--- output: mutant 1 ---' not in lines
    assert run_file(calc, 'applied.txt').read_text() == 'x\n'


def test_mutant_run_screen_carries_from_a_screen_that_ran_the_patch(calc):
    p1 = make_mutant(calc, 1, *A)
    for _ in range(3):
        result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
        assert result.returncode == 0, result.stdout + result.stderr
    first = mutant_line(mutant_lines(calc, 'task-1-screen.log'), 1)
    assert first.startswith(f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: ')
    tests = first.split(' tests: ')[1]
    # Screen 2's line is itself carried, so screen 3 never carries from it.
    for name in ('task-1-screen-2.log', 'task-1-screen-3.log'):
        assert mutant_line(mutant_lines(calc, name), 1) == carried(1, p1, 'task-1-screen.log') + tests


def test_mutant_run_screen_runs_a_patch_whose_bytes_changed(calc):
    make_mutant(calc, 1, *A)
    p2 = make_mutant(calc, 2, *W)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    p1 = make_mutant(calc, 1, *M)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1).startswith(f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} ')
    assert mutant_line(lines, 2).startswith(carried(2, p2, 'task-1-mutants.log'))
    assert 'screen: carried 1 of 2 from earlier runs' in lines


def test_mutant_run_screen_runs_a_patch_caught_under_another_command(calc):
    neg = [*PYTEST, '-k', 'neg']
    p2 = make_mutant(calc, 2, *W)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *neg, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    make_mutant(calc, 1, *A)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    assert mutant_line(mutant_lines(calc, 'task-1-mutants-2.log'), 1).startswith('mutant 1: CAUGHT exit 1 ')
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *neg, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 2).startswith(carried(2, p2, 'task-1-mutants.log'))
    assert mutant_line(lines, 1).startswith('mutant 1: SURVIVED exit 0 ')


def test_mutant_run_screen_runs_a_patch_caught_only_under_a_longer_command(calc):
    # W's only catch is under a command that starts with the screen's command.
    p1 = make_mutant(calc, 1, *W)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, '-k', 'neg', cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    # The witness: a run on PYTEST that catches A alone, while W is withdrawn.
    withdrawn = p1.rename(p1.with_name('task-1-mutant-1.patch.withdrawn'))
    p2 = make_mutant(calc, 2, *A)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    withdrawn.rename(p1)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1).startswith(f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: ')
    assert mutant_line(lines, 2).startswith(carried(2, p2, 'task-1-mutants-2.log'))
    assert 'screen: carried 1 of 2 from earlier runs' in lines


def test_mutant_run_screen_runs_survivors_and_invalid_mutants_again(calc):
    make_mutant(calc, 1, *S)
    make_mutant(calc, 2, *X)
    p3 = make_mutant(calc, 3, *W)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 1, full.stdout + full.stderr
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1).startswith('mutant 1: SURVIVED exit 0 ')
    assert mutant_line(lines, 2).startswith('mutant 2: INVALID exit 2 ')
    assert mutant_line(lines, 3).startswith(carried(3, p3, 'task-1-mutants.log'))


def test_mutant_run_screen_marks_a_carried_patch_that_no_longer_applies_invalid(calc):
    p1 = make_mutant(calc, 1, *A)
    p2 = make_mutant(calc, 2, *W)
    base = head_sha(calc)
    full = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    (calc / 'calc.py').write_text(CALC.replace('return a + b', 'return b + a'))
    git('commit', '-qam', 'swap', cwd=calc)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1) == f'mutant 1: INVALID exit - sha256 {patch_sha(p1)} reason: does not apply'
    assert 'result: caught 1, survived 0, invalid 1' in lines
    assert mutant_line(lines, 2).startswith(carried(2, p2, 'task-1-mutants.log'))


def test_mutant_run_screen_counts_carried_mutants_and_joins_their_tests(calc):
    p1 = make_mutant(calc, 1, *A)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    make_mutant(calc, 2, *M)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert 'result: caught 2, survived 0, invalid 0' in lines
    assert 'screen: carried 1 of 2 from earlier runs' in lines
    assert mutant_line(lines, 1).startswith(carried(1, p1, 'task-1-mutants.log'))
    assert mutant_line(lines, 2).startswith('mutant 2: CAUGHT exit 1 ')
    assert 'test test_calc::test_add_small: caught 1 2' in lines
    assert '--- output: mutant 2 ---' in lines
    assert '--- output: mutant 1 ---' not in lines
    assert result.stdout.splitlines()[1] == 'screen: carried 1 of 2 from earlier runs'


# Parametrized IDs that hold spaces inside their brackets, a comma and a nested bracket among them.
TEST_SPACED = '''import pytest

from calc import add


@pytest.mark.parametrize('pair', [(1, 2), (2, 2)], ids=['one two', 'a[b] c, d'])
def test_x(pair):
    assert add(*pair) == sum(pair)
'''
SPACED_IDS = ['test_spaced::test_x[one two]', 'test_spaced::test_x[a[b] c, d]']


def test_mutant_run_screen_keeps_a_carried_test_id_with_spaces_whole(calc):
    (calc / 'test_spaced.py').write_text(TEST_SPACED)
    git('add', 'test_spaced.py', cwd=calc)
    git('commit', '-qm', 'spaced ids', cwd=calc)
    p1 = make_mutant(calc, 1, *A)
    cmd = [*PYTEST[:-1], 'test_spaced.py']
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    assert run_section(mutant_lines(calc), 'tests') == [f'test {x}: caught 1' for x in SPACED_IDS]
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1) == carried(1, p1, 'task-1-mutants.log') + ' '.join(SPACED_IDS)
    assert run_section(lines, 'tests') == [f'test {x}: caught 1' for x in SPACED_IDS]


# pytest writes a string parameter into its ID as it is: here an unmatched '[' and '(' ...
TEST_ODD = '''import pytest

from calc import add


@pytest.mark.parametrize('s', ['[', '('])
def test_x(s):
    assert add(len(s), 1) == 2


def test_y():
    assert add(2, 3) == 5
'''
ODD_IDS = ['test_odd::test_x[[]', 'test_odd::test_x[(]', 'test_odd::test_y']
# ... and a '::' after a space, and a '] ' whose next text has a space before its '::'.
TEST_COLONS = '''import pytest

from calc import add


@pytest.mark.parametrize('s', ['a std::vector', 'a] b c::d'])
def test_x(s):
    assert add(len(s), 1) == len(s) + 1


def test_y():
    assert add(2, 3) == 5
'''
COLON_IDS = ['test_colons::test_x[a std::vector]', 'test_colons::test_x[a] b c::d]', 'test_colons::test_y']


def check_carried_ids(repo, name, source, ids):
    '''Commit test file name, catch mutant A with it, and check that a screen carries the catch with each of ids whole.'''
    (repo / name).write_text(source)
    git('add', name, cwd=repo)
    git('commit', '-qm', name, cwd=repo)
    p1 = make_mutant(repo, 1, *A)
    cmd = [*PYTEST[:-1], name]
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(repo), '--', *cmd, cwd=repo, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    assert run_section(mutant_lines(repo), 'tests') == [f'test {x}: caught 1' for x in ids]
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(repo), '--', *cmd, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo, 'task-1-screen.log')
    assert mutant_line(lines, 1) == carried(1, p1, 'task-1-mutants.log') + ' '.join(ids)
    assert run_section(lines, 'tests') == [f'test {x}: caught 1' for x in ids]


def test_mutant_run_screen_splits_carried_ids_after_an_unmatched_bracket(calc):
    check_carried_ids(calc, 'test_odd.py', TEST_ODD, ODD_IDS)


def test_mutant_run_screen_keeps_double_colons_in_a_carried_ids_brackets(calc):
    check_carried_ids(calc, 'test_colons.py', TEST_COLONS, COLON_IDS)


def one_param_tests(param):
    '''A test file with test_x parametrized on param alone, then test_y; mutant A fails both.'''
    return f'''import pytest

from calc import add


@pytest.mark.parametrize('s', [{param!r}])
def test_x(s):
    assert add(len(s), 1) == len(s) + 1


def test_y():
    assert add(2, 3) == 5
'''


# Balanced brackets that hold "] " and then "name::", and an ID that holds ": caught ".
ATTRIBUTE = '[[nodiscard]] std::string f();'
INDEX = 'arr[0] std::size_t'
CAUGHT_IN_ID = 'a: caught 1'


def test_mutant_run_screen_keeps_a_carried_id_whose_brackets_hold_an_attribute(calc):
    ids = [f'test_attribute::test_x[{ATTRIBUTE}]', 'test_attribute::test_y']
    check_carried_ids(calc, 'test_attribute.py', one_param_tests(ATTRIBUTE), ids)


def test_mutant_run_screen_keeps_a_carried_id_whose_brackets_hold_an_index_then_a_name(calc):
    ids = [f'test_index::test_x[{INDEX}]', 'test_index::test_y']
    check_carried_ids(calc, 'test_index.py', one_param_tests(INDEX), ids)


def test_mutant_run_screen_keeps_a_carried_id_that_holds_caught_whole(calc):
    ids = [f'test_caught_id::test_x[{CAUGHT_IN_ID}]', 'test_caught_id::test_y']
    check_carried_ids(calc, 'test_caught_id.py', one_param_tests(CAUGHT_IN_ID), ids)


def test_mutant_run_screen_takes_carried_tests_by_the_earlier_mutant_number(calc):
    p1 = make_mutant(calc, 1, *W)
    p2 = make_mutant(calc, 2, *M)
    p11 = make_mutant(calc, 11, *A)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    assert run_section(mutant_lines(calc), 'tests') == [
        'test test_calc::test_neg: caught 1',
        'test test_calc::test_add_small: caught 2 11',
        'test test_calc::test_add_large: caught 2 11',
    ]
    # W alone, now mutant 2: its earlier line is mutant 1's, and 1 is not 11.
    p11.unlink()
    p2.write_bytes(p1.read_bytes())
    p1.unlink()
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 2) == carried(2, p2, 'task-1-mutants.log') + 'test_calc::test_neg'
    assert run_section(lines, 'tests') == ['test test_calc::test_neg: caught 2']


# Four tests that A (a - b), M (a * b) and D (a + a) fail in overlapping sets: M fails zero, small and twin.
TEST_SHARED = '''from calc import add


def test_add_zero():
    assert add(3, 0) == 3


def test_add_small():
    assert add(1, 2) == 3


def test_add_twin():
    assert add(3, 3) == 6


def test_add_two_twos():
    assert add(2, 2) == 4
'''
D = ('return a + b', 'return a + a')  # wrong when a != b


def test_mutant_run_screen_finds_the_earlier_number_anywhere_in_a_tests_line(calc):
    (calc / 'test_shared.py').write_text(TEST_SHARED)
    git('add', 'test_shared.py', cwd=calc)
    git('commit', '-qm', 'shared catches', cwd=calc)
    p1 = make_mutant(calc, 1, *A)
    p2 = make_mutant(calc, 2, *M)
    p3 = make_mutant(calc, 3, *D)
    cmd = [*PYTEST[:-1], 'test_shared.py']
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    # Mutant 2 sits in the middle, last, nowhere and first.
    assert run_section(mutant_lines(calc), 'tests') == [
        'test test_shared::test_add_small: caught 1 2 3',
        'test test_shared::test_add_twin: caught 1 2',
        'test test_shared::test_add_two_twos: caught 1',
        'test test_shared::test_add_zero: caught 2 3',
    ]
    # M alone, now mutant 5, a number that no earlier tests line holds.
    p5 = run_file(calc, 'task-1-mutant-5.patch')
    p5.write_bytes(p2.read_bytes())
    for p in (p1, p2, p3):
        p.unlink()
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 5) == carried(5, p5, 'task-1-mutants.log') + (
        'test_shared::test_add_zero test_shared::test_add_small test_shared::test_add_twin'
    )
    assert run_section(lines, 'tests') == [
        'test test_shared::test_add_small: caught 5',
        'test test_shared::test_add_twin: caught 5',
        'test test_shared::test_add_zero: caught 5',
    ]


def test_mutant_run_screen_adds_no_tests_for_a_catch_its_run_file_lists_no_test_for(calc):
    p1 = make_mutant(calc, 1, *A)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    # A newer run file that holds the catch, and no tests section.
    fake_run_file(calc, 'task-1-mutants-2.log', 'task-1-mutants.log', f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: t::x')
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1) == carried(1, p1, 'task-1-mutants-2.log') + 't::x'
    assert 'result: caught 1, survived 0, invalid 0' in lines
    assert run_section(lines, 'tests') == []


def test_mutant_run_screen_reads_carried_tests_from_the_tests_section_only(calc):
    p1 = make_mutant(calc, 1, *A)
    cmd = ['sh', '-c', 'echo "--- tests ---"; echo "test fake::id: caught 1"; "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    assert 'test fake::id: caught 1' in mutant_lines(calc)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1).startswith(carried(1, p1, 'task-1-mutants.log'))
    assert run_section(lines, 'tests') == ['test test_calc::test_add_small: caught 1', 'test test_calc::test_add_large: caught 1']


def test_mutant_run_screen_carries_the_newest_catch(calc):
    p1 = make_mutant(calc, 1, *A)
    for flags in (['--screen'], [], ['--screen']):
        result = run(MUTANT_RUN, *flags, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
        assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc, 'task-1-screen.log'), 1).startswith('mutant 1: CAUGHT exit 1 ')
    # A task-1-mutants file outranks a screen.
    assert mutant_line(mutant_lines(calc, 'task-1-screen-2.log'), 1).startswith(carried(1, p1, 'task-1-mutants.log'))
    (calc / 'test_calc.py').write_text(TEST_CALC + '\n\ndef test_add_mixed():\n    assert add(2, 5) == 7\n')
    git('commit', '-qam', 'mixed', cwd=calc)
    for flags in ([], ['--screen']):
        result = run(MUTANT_RUN, *flags, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
        assert result.returncode == 0, result.stdout + result.stderr
    # A higher number outranks a lower one.
    line = mutant_line(mutant_lines(calc, 'task-1-screen-3.log'), 1)
    assert line.startswith(carried(1, p1, 'task-1-mutants-2.log'))
    assert 'test_calc::test_add_mixed' in line.split(' tests: ')[1].split()


def test_mutant_run_screen_ranks_runs_by_number_not_by_name(calc):
    p1 = make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    # By name, task-1-screen-9.log sorts after task-1-screen-10.log.
    for k in (9, 10):
        run_file(calc, f'task-1-screen-{k}.log').write_bytes(run_file(calc, 'task-1-screen.log').read_bytes())
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc, 'task-1-screen-2.log'), 1).startswith(carried(1, p1, 'task-1-screen-10.log'))


def test_mutant_run_screen_compares_a_multi_line_command_whole(calc):
    make_mutant(calc, 1, *A)
    cmd = ['sh', '-c', 'true\n"$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    assert mutant_lines(calc)[1] == "command: sh -c 'true"
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'screen: carried 1 of 1 from earlier runs' in mutant_lines(calc, 'task-1-screen.log')
    other = ['sh', '-c', cmd[2] + ' -k add', sys.executable]
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *other, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'screen: carried 0 of 1 from earlier runs' in mutant_lines(calc, 'task-1-screen-2.log')


def test_mutant_run_screen_reads_catches_from_the_mutants_section_only(calc):
    p1 = make_mutant(calc, 1, *S)
    p2 = make_mutant(calc, 2, *W)
    fake = f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: t::x'
    cmd = ['sh', '-c', f'echo "{fake}"; "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 1, full.stdout + full.stderr
    lines = mutant_lines(calc)
    assert mutant_line(run_section(lines, 'mutants'), 1).startswith('mutant 1: SURVIVED exit 0 ')
    assert fake in lines
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    found = run_section(mutant_lines(calc, 'task-1-screen.log'), 'mutants')
    assert mutant_line(found, 1).startswith('mutant 1: SURVIVED exit 0 ')
    assert mutant_line(found, 2).startswith(carried(2, p2, 'task-1-mutants.log'))


def test_mutant_run_screen_reads_no_catch_from_a_failed_baselines_output(calc):
    p1 = make_mutant(calc, 1, *A)
    p2 = make_mutant(calc, 2, *W)
    flag = run_file(calc, 'flag')
    flag.write_text('')
    fake = f'mutant 1: CAUGHT exit 1 sha256 {patch_sha(p1)} tests: t::x'
    cmd = [
        'sh', '-c', f'echo "--- mutants ---"; echo "{fake}"; test -e "$1" && exit 1; '
        '"$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable, str(flag),
    ]
    failed = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert failed.returncode == 3, failed.stdout + failed.stderr
    lines = mutant_lines(calc)
    at = lines.index('--- output: baseline ---')
    assert lines[at + 1:at + 3] == ['--- mutants ---', fake]
    # A run with no flag that catches W alone, while mutant 1 is withdrawn.
    flag.unlink()
    withdrawn = p1.rename(p1.with_name('task-1-mutant-1.patch.withdrawn'))
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    withdrawn.rename(p1)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    found = run_section(mutant_lines(calc, 'task-1-screen.log'), 'mutants')
    assert mutant_line(found, 1).startswith('mutant 1: CAUGHT exit 1 ')
    assert mutant_line(found, 2).startswith(carried(2, p2, 'task-1-mutants-2.log'))


def test_mutant_run_screen_reads_only_its_own_tasks_runs(calc):
    for task in ('10', '1.1'):
        make_mutant(calc, 1, *A, task=task)
        full = run(MUTANT_RUN, 'plan.md', task, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
        assert full.returncode == 0, full.stdout + full.stderr
        assert mutant_line(mutant_lines(calc, f'task-{task}-mutants.log'), 1).startswith('mutant 1: CAUGHT exit 1 ')
    p2 = make_mutant(calc, 2, *W)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    p1 = make_mutant(calc, 1, *A)
    assert patch_sha(p1) == patch_sha(run_file(calc, 'task-10-mutant-1.patch')) == patch_sha(run_file(calc, 'task-1.1-mutant-1.patch'))
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1).startswith('mutant 1: CAUGHT exit 1 ')
    assert mutant_line(lines, 2).startswith(carried(2, p2, 'task-1-mutants.log'))


def test_mutant_run_screen_skips_a_failed_baseline_and_look_alike_names(calc):
    p1 = make_mutant(calc, 1, *A)
    flag = run_file(calc, 'flag')
    flag.write_text('')
    cmd = ['sh', '-c', 'test -e "$1" && exit 1; "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable, str(flag)]
    failed = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert failed.returncode == 3, failed.stdout + failed.stderr
    flag.unlink()
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    p2 = make_mutant(calc, 2, *W)
    for name in ('task-1-screen-01.log', 'task-1-mutants-x.log'):
        fake_run_file(calc, name, 'task-1-mutants-2.log', f'mutant 2: CAUGHT exit 1 sha256 {patch_sha(p2)} tests: test_calc::test_neg')
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert lines[0] == 'mutant-run: Task 1, screen 1'
    assert mutant_line(lines, 1).startswith(carried(1, p1, 'task-1-mutants-2.log'))
    assert mutant_line(lines, 2).startswith('mutant 2: CAUGHT exit 1 ')


def test_mutant_run_screen_carries_every_patch_whose_sha_was_caught(calc):
    p1 = make_mutant(calc, 1, *A)
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    p2 = run_file(calc, 'task-1-mutant-2.patch')
    p2.write_bytes(p1.read_bytes())
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc, 'task-1-screen.log')
    assert mutant_line(lines, 1).startswith(carried(1, p1, 'task-1-mutants.log'))
    assert mutant_line(lines, 2).startswith(carried(2, p2, 'task-1-mutants.log'))
    assert 'screen: carried 2 of 2 from earlier runs' in lines


def start_slow_mutant_run(repo):
    '''Start mutant-run on SLOW in a session of its own, so killpg reaches every process it starts.'''
    return subprocess.Popen(
        [str(MUTANT_RUN), 'plan.md', '1', head_sha(repo), '--', *SLOW],
        cwd=repo, env=PY_ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def wait_for_the_applied_mutant(repo, proc):
    # The marker is written before the patch is applied, so the marker alone
    # does not show that calc.py holds the mutant yet.
    marker = run_file(repo, 'mutant-active')
    deadline = time.monotonic() + KILL_WAIT_SECONDS
    while time.monotonic() < deadline:
        if marker.exists() and 'a - b' in (repo / 'calc.py').read_text():
            return
        time.sleep(0.05)
    os.killpg(proc.pid, signal.SIGKILL)
    pytest.fail('the mutant was never applied')


def test_mutant_run_reverses_its_patch_when_terminated(calc):
    make_mutant(calc, 1, *A)
    proc = start_slow_mutant_run(calc)
    wait_for_the_applied_mutant(calc, proc)
    os.killpg(proc.pid, signal.SIGTERM)
    proc.wait(timeout=KILL_WAIT_SECONDS)
    assert proc.returncode == 143
    assert (calc / 'calc.py').read_text() == CALC
    assert not run_file(calc, 'mutant-active').exists()
    assert no_mutant_run_file(calc)


def test_mutant_run_recovers_a_patch_a_killed_run_left_applied(calc):
    make_mutant(calc, 1, *A)
    proc = start_slow_mutant_run(calc)
    wait_for_the_applied_mutant(calc, proc)
    os.killpg(proc.pid, signal.SIGKILL)
    proc.wait(timeout=KILL_WAIT_SECONDS)
    assert run_file(calc, 'mutant-active').exists()
    assert 'a - b' in (calc / 'calc.py').read_text()
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', 'true', cwd=calc, env=PY_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    assert 'note: reversed task-1-mutant-1.patch, left applied by a killed run' in mutant_lines(calc)
    assert (calc / 'calc.py').read_text() == CALC
    assert not run_file(calc, 'mutant-active').exists()


def test_mutant_run_screen_header_keeps_the_note_between_the_screen_line_and_revert(calc):
    make_mutant(calc, 1, *A)
    proc = start_slow_mutant_run(calc)
    wait_for_the_applied_mutant(calc, proc)
    os.killpg(proc.pid, signal.SIGKILL)
    proc.wait(timeout=KILL_WAIT_SECONDS)
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_lines(calc, 'task-1-screen.log')[5:9] == [
        'result: caught 1, survived 0, invalid 0',
        'screen: carried 0 of 1 from earlier runs',
        'note: reversed task-1-mutant-1.patch, left applied by a killed run',
        'revert: none: no file outside the tests and the project config changed',
    ]


def process_group_is_gone(pgid):
    # A killed child is reaped by init, not at once, so allow it a moment. A
    # surviving `sleep 30` stays in the group far longer than this.
    deadline = time.monotonic() + KILL_WAIT_SECONDS
    while time.monotonic() < deadline:
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.05)
    os.killpg(pgid, signal.SIGKILL)
    return False


def test_mutant_run_marks_a_hung_mutant_invalid_after_its_time_limit(calc):
    make_mutant(calc, 1, *A)
    env = {**PY_ENV, 'MUTANT_RUN_TIMEOUT': '2'}
    start = time.monotonic()
    # Its own session, so every process it starts stays in one process group
    # that the test can check is empty: the command's output goes to a file,
    # so a grandchild that survives the time limit holds no pipe open.
    proc = subprocess.Popen(
        [str(MUTANT_RUN), 'plan.md', '1', head_sha(calc), '--', *SLOW],
        cwd=calc, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        start_new_session=True,
    )
    out, err = proc.communicate(timeout=30)
    elapsed = time.monotonic() - start
    assert proc.returncode == 1, out + err
    assert elapsed < 15
    assert process_group_is_gone(proc.pid)
    assert mutant_line(mutant_lines(calc), 1).endswith('reason: timeout after 2s')
    assert (calc / 'calc.py').read_text() == CALC


# A suite that sends itself SIGINT or SIGQUIT, as build/cc_guide/test_probes.py
# does, needs both at their defaults. The last test checks that the command
# stays in mutant-run's process group, so a signal sent to that group still
# reaches it, and the hung-mutant test's group check still covers it.
SIGNALS_TEST = '''import os
import signal


def test_sigint_raises_keyboard_interrupt():
    assert signal.getsignal(signal.SIGINT) is signal.default_int_handler


def test_sigquit_is_at_its_default():
    assert signal.getsignal(signal.SIGQUIT) == signal.SIG_DFL


def test_the_command_shares_the_callers_process_group():
    assert os.getpgrp() == int(os.environ['EXPECT_PGID'])
'''


def test_mutant_run_starts_its_command_with_sigint_and_sigquit_at_their_defaults(calc):
    # A non-interactive bash starts a background job with SIGINT and SIGQUIT
    # ignored, so without a reset such a suite fails its baseline.
    (calc / 'test_signals.py').write_text(SIGNALS_TEST)
    git('add', 'test_signals.py', cwd=calc)
    git('commit', '-qm', 'signals', cwd=calc)
    make_mutant(calc, 1, *A)
    env = {**PY_ENV, 'EXPECT_PGID': str(os.getpgrp())}
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, 'test_signals.py', cwd=calc, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_line(mutant_lines(calc), 1).startswith('mutant 1: CAUGHT exit 1 ')


def test_mutant_run_keeps_dotted_task_ids_apart(calc):
    make_mutant(calc, 1, *A, task='2')
    make_mutant(calc, 1, *S, task='2.1')
    result = run(MUTANT_RUN, 'plan.md', 2, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    found = [x for x in mutant_lines(calc, 'task-2-mutants.log') if re.match(r'mutant \d+: ', x)]
    assert len(found) == 1
    assert found[0].startswith('mutant 1: CAUGHT ')
    assert not run_file(calc, 'task-2.1-mutants.log').exists()


@pytest.mark.parametrize('argv', [
    [], ['plan.md'], ['plan.md', 1], ['plan.md', 1, '--'], ['plan.md', 1, 'x', 'true'],
    ['plan.md', 1, '--', 'true'], ['plan.md', 1, 'HEAD', '--'], ['plan.md', 1, 'HEAD', 'x', 'true'],
    ['--screen'], ['--screen', 'plan.md', 1, 'HEAD', '--'], ['plan.md', 1, 'HEAD', '--screen', 'true'],
])
def test_mutant_run_rejects_bad_arguments(committed, argv):
    result = run(MUTANT_RUN, *argv, cwd=committed, env=PY_ENV)
    assert result.returncode == 2
    assert 'usage: mutant-run [--screen] PLAN_FILE TASK_NUMBER BASE -- TEST_COMMAND [ARGS...]' in result.stderr


@pytest.mark.parametrize('task', ['../x', 'a/b', 'x', '.1', '1.', ''])
def test_mutant_run_refuses_a_task_number_that_is_not_an_id(committed, task):
    result = run(MUTANT_RUN, 'plan.md', task, head_sha(committed), '--', 'sh', '-c', 'touch ran', cwd=committed, env=PY_ENV)
    assert result.returncode == 2
    assert 'mutant-run: bad task number' in result.stderr
    assert not (committed / 'ran').exists()
    assert not (committed / '.sdd').exists()


# ── mutant-run: BASE ─────────────────────────────────────────────────────

def side_commit(repo, start='HEAD'):
    '''Commit a file on a side branch cut from start, switch back, and return the commit's sha: not an ancestor of HEAD.'''
    git('checkout', '-q', '-b', 'side', start, cwd=repo)
    (repo / 'side.txt').write_text('side\n')
    git('add', 'side.txt', cwd=repo)
    git('commit', '-qm', 'side', cwd=repo)
    sha = head_sha(repo)
    git('checkout', '-q', '-', cwd=repo)
    return sha


def test_mutant_run_requires_a_base(calc):
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'usage: mutant-run [--screen] PLAN_FILE TASK_NUMBER BASE -- TEST_COMMAND [ARGS...]' in result.stderr
    assert no_mutant_run_file(calc)


def test_mutant_run_refuses_a_base_that_is_not_a_commit(calc):
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, 'nosuch', '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'mutant-run: bad BASE: nosuch' in result.stderr
    assert no_mutant_run_file(calc)


def test_mutant_run_refuses_a_base_that_is_not_an_ancestor_of_head(calc):
    sha = side_commit(calc)
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, sha, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'HEAD is not a descendant of BASE' in result.stderr
    assert no_mutant_run_file(calc)


def test_mutant_run_records_base_as_a_full_sha(calc):
    make_mutant(calc, 1, *A)
    full = head_sha(calc)
    result = run(MUTANT_RUN, 'plan.md', 1, full[:7], '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_lines(calc)[3] == f'base: {full}'


def test_mutant_run_recovers_before_it_checks_base(calc):
    make_mutant(calc, 1, *A)
    proc = start_slow_mutant_run(calc)
    wait_for_the_applied_mutant(calc, proc)
    os.killpg(proc.pid, signal.SIGKILL)
    proc.wait(timeout=KILL_WAIT_SECONDS)
    assert 'a - b' in (calc / 'calc.py').read_text()
    result = run(MUTANT_RUN, 'plan.md', 1, 'nosuch', '--', 'true', cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert 'bad BASE' in result.stderr
    assert (calc / 'calc.py').read_text() == CALC
    assert not run_file(calc, 'mutant-active').exists()


def test_mutant_run_records_the_base_it_is_given_when_head_is_past_it(calc):
    make_mutant(calc, 1, *A)
    base = head_sha(calc)
    (calc / 'notes.txt').write_text('later\n')
    git('add', 'notes.txt', cwd=calc)
    git('commit', '-qm', 'later', cwd=calc)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert lines[2] == f'head: {head_sha(calc)}'
    assert lines[3] == f'base: {base}'
    assert lines[2] != f'head: {base}'


def test_mutant_run_refuses_a_base_that_names_a_tree(calc):
    make_mutant(calc, 1, *A)
    tree = git('rev-parse', 'HEAD^{tree}', cwd=calc).stdout.strip()
    result = run(MUTANT_RUN, 'plan.md', 1, tree, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert f'mutant-run: bad BASE: {tree}' in result.stderr.splitlines()
    assert no_mutant_run_file(calc)


def test_mutant_run_names_a_refused_base_as_it_was_given(calc):
    short = side_commit(calc)[:7]
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, short, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert f'mutant-run: HEAD is not a descendant of BASE {short}' in result.stderr.splitlines()
    assert no_mutant_run_file(calc)


@pytest.mark.parametrize('kind', ['not a commit', 'not an ancestor'])
def test_mutant_run_checks_base_before_it_refuses_a_dirty_tree(calc, kind):
    if kind == 'not a commit':
        base = 'nosuch'
        want = 'mutant-run: bad BASE: nosuch'
    else:
        base = side_commit(calc)
        want = f'mutant-run: HEAD is not a descendant of BASE {base}'
    make_mutant(calc, 1, *A)
    (calc / 'scratch.txt').write_text('x\n')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', 'sh', '-c', 'touch ran', cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert want in result.stderr.splitlines()
    assert 'scratch.txt' not in result.stderr
    assert not (calc / 'ran').exists()


@pytest.mark.parametrize('base', ['', '--', '-n'])
def test_mutant_run_refuses_a_base_that_is_empty_or_looks_like_an_option(calc, base):
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert f'mutant-run: bad BASE: {base}' in result.stderr.splitlines()
    assert no_mutant_run_file(calc)


def test_mutant_run_refuses_a_base_on_a_diverged_branch(calc):
    sibling = side_commit(calc, start='HEAD~1')
    fork = git('rev-parse', 'HEAD~1', cwd=calc).stdout.strip()
    assert git('merge-base', sibling, 'HEAD', cwd=calc).stdout.strip() == fork
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, sibling, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 2
    assert f'mutant-run: HEAD is not a descendant of BASE {sibling}' in result.stderr.splitlines()
    assert no_mutant_run_file(calc)


# ── mutant-run: the revert ───────────────────────────────────────────────

# Every test file, so a file that cannot load on the revert shows beside the others.
PYTEST_ALL = [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider']

HALF = 'def half(a):\n    return a / 2\n'
HALF_HEAD = 'def half(a):\n    return a // 2\n'
TEST_HALF_BASE = '''from half import half


def test_half_even():
    assert half(4) == 2
'''
TEST_HALF = TEST_HALF_BASE + (
    '\n\ndef test_half_floors():\n    assert half(3) == 1\n'
    '\n\ndef test_half_zero():\n    assert half(0) == 0\n'
)
TEST_PARAM = '''import pytest


@pytest.mark.parametrize('x', [1], ids=['a&b'])
def test_p(x):
    assert True
'''
NEWMOD = 'def g():\n    return 1\n'
TEST_NEWMOD = '''from newmod import g


def test_g():
    assert g() == 1
'''
TEST_SKIP = '''import pytest


def test_g_skip():
    pytest.importorskip('newmod')
'''
H = ('return a // 2', 'return a // 3')  # test_half_even fails
# Hangs only on the revert, where half.py divides again.
SLOW_REVERT = ['sh', '-c', 'grep -q "a / 2" half.py && sleep 30; "$0" -m pytest -q -p no:cacheprovider', sys.executable]
# The baseline and a mutant run before the revert, so allow them time too.
REVERT_WAIT_SECONDS = 30


@pytest.fixture
def changed(calc):
    '''calc with a BASE commit and a task commit on it; returns (repo, base).

    The task floors half(), adds two tests for it (test_half_zero passes on the
    old code too), adds newmod.py with a test file that imports it at its top,
    and adds a test that importorskips it. BASE's test_param.py has a case whose
    ID XML escapes.'''
    (calc / 'half.py').write_text(HALF)
    (calc / 'test_half.py').write_text(TEST_HALF_BASE)
    (calc / 'test_param.py').write_text(TEST_PARAM)
    git('add', 'half.py', 'test_half.py', 'test_param.py', cwd=calc)
    git('commit', '-qm', 'base', cwd=calc)
    base = head_sha(calc)
    (calc / 'half.py').write_text(HALF_HEAD)
    (calc / 'test_half.py').write_text(TEST_HALF)
    (calc / 'newmod.py').write_text(NEWMOD)
    (calc / 'test_newmod.py').write_text(TEST_NEWMOD)
    (calc / 'test_skip.py').write_text(TEST_SKIP)
    git('add', 'half.py', 'test_half.py', 'newmod.py', 'test_newmod.py', 'test_skip.py', cwd=calc)
    git('commit', '-qm', 'task', cwd=calc)
    return calc, base


def commit_files(repo, files, message):
    '''Write each file (text or bytes), creating its directory, commit them all, and return the new HEAD.'''
    for path, content in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            (repo / path).write_bytes(content)
        else:
            (repo / path).write_text(content)
    git('add', '--', *[f':(literal){p}' for p in files], cwd=repo)
    git('commit', '-qm', message, cwd=repo)
    return head_sha(repo)


def stamp(path, word):
    '''A config file's text that differs by word. A pytest.ini keeps its section, so pytest still reads it.'''
    section = '[pytest]\n' if path.endswith('pytest.ini') else ''
    return f'{section}# {word}\n'


def run_section(lines, name):
    '''The lines of the run file's "--- <name> ---" section, up to the next section.'''
    start = lines.index(f'--- {name} ---') + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith('--- ')), len(lines))
    return lines[start:end]


def path_lines(lines):
    return [x for x in lines if x.startswith('path: ')]


def tree_is_head(repo):
    return run('git', 'diff', '--quiet', 'HEAD', cwd=repo).returncode == 0


def test_mutant_run_lists_each_test_on_the_revert(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo)
    result_line = 'result: caught 1, survived 0, invalid 0'
    revert_line = 'revert: ran, exit 1, failed 1, not loaded 1, skipped 1, passed 6'
    assert result_line in lines
    assert revert_line in lines
    assert lines.index(revert_line) > lines.index(result_line)
    revert = run_section(lines, 'revert')
    patch = run_file(repo, 'task-1-revert.patch')
    assert 'path: half.py' in revert
    assert 'path: newmod.py' in revert
    assert f'sha256: {patch_sha(patch)}' in revert
    assert any(x.startswith('failed test_half::test_half_floors: AssertionError') for x in revert)
    [not_loaded] = [x for x in revert if x.startswith('not loaded test_newmod: ')]
    assert 'newmod' in not_loaded.removeprefix('not loaded test_newmod: ')
    assert any(x.startswith('skipped test_skip::test_g_skip: ') for x in revert)
    assert 'passed test_half::test_half_even' in revert
    assert 'passed test_half::test_half_zero' in revert
    assert run_section(lines, 'tests') == ['test test_half::test_half_even: caught 1']
    assert '--- output: revert ---' in lines
    out = result.stdout.splitlines()
    assert out[-1].startswith('run: ')
    assert out[-2] == revert_line
    assert tree_is_head(repo)
    assert (repo / 'newmod.py').exists()
    assert not run_file(repo, 'mutant-active').exists()


def test_mutant_run_screen_runs_the_revert_as_a_run_does(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo, 'task-1-screen.log')
    revert_line = 'revert: ran, exit 1, failed 1, not loaded 1, skipped 1, passed 6'
    assert lines[7] == revert_line
    assert 'path: half.py' in run_section(lines, 'revert')
    assert 'passed test_half::test_half_zero' in run_section(lines, 'revert')
    assert '--- output: revert ---' in lines
    assert result.stdout.splitlines()[-2] == revert_line
    assert tree_is_head(repo)


def test_mutant_run_screen_runs_the_baseline_and_the_revert_when_all_is_carried(changed):
    repo, base = changed
    p1 = make_mutant(repo, 1, *H, path='half.py')
    full = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo, 'task-1-screen.log')
    assert mutant_line(lines, 1).startswith(carried(1, p1, 'task-1-mutants.log'))
    assert 'screen: carried 1 of 1 from earlier runs' in lines
    assert '--- output: baseline ---' in lines
    assert any(x.startswith('revert: ran, exit ') for x in lines)


def test_mutant_run_screen_stops_on_a_failing_baseline_when_every_patch_has_a_catch(calc):
    make_mutant(calc, 1, *A)
    flag = run_file(calc, 'flag')
    cmd = ['sh', '-c', 'test -e "$1" && exit 1; "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable, str(flag)]
    full = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert full.returncode == 0, full.stdout + full.stderr
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'screen: carried 1 of 1 from earlier runs' in mutant_lines(calc, 'task-1-screen.log')
    flag.write_text('')
    result = run(MUTANT_RUN, '--screen', 'plan.md', 1, head_sha(calc), '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert mutant_lines(calc, 'task-1-screen-2.log')[5] == 'result: baseline failed, exit 1'


def test_mutant_run_keeps_test_and_config_files_at_head(calc):
    kept = [
        'pyproject.toml', 'pkg/pyproject.toml', 'uv.lock', '.python-version', 'requirements-dev.txt',
        'pytest.ini', 'tests/helper.py',
    ]
    base = commit_files(calc, {p: stamp(p, 'base') for p in kept}, 'base')
    double = '\n\ndef double(a):\n    return 2 * a\n'
    commit_files(calc, {**{p: stamp(p, 'task') for p in kept}, 'calc.py': CALC + double}, 'task')
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert path_lines(mutant_lines(calc)) == ['path: calc.py'], result.stdout + result.stderr


def test_mutant_run_writes_revert_none_when_only_tests_and_config_changed(calc):
    base = head_sha(calc)
    test_calc = TEST_CALC + '\n\ndef test_add_zero():\n    assert add(0, 0) == 0\n'
    commit_files(calc, {'test_calc.py': test_calc, 'pyproject.toml': '[project]\nname = "demo"\n'}, 'task')
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    lines = mutant_lines(calc)
    assert 'revert: none: no file outside the tests and the project config changed' in lines, result.stdout + result.stderr
    assert '--- revert ---' not in lines
    assert '--- output: revert ---' not in lines
    assert not run_file(calc, 'task-1-revert.patch').exists()


def test_mutant_run_round_trips_a_deleted_file_and_a_new_script(calc):
    base = commit_files(calc, {'old.py': 'OLD = 1\n'}, 'base')
    git('rm', '-q', 'old.py', cwd=calc)
    (calc / 'tool.sh').write_text('#!/bin/sh\necho tool\n')
    (calc / 'tool.sh').chmod(0o755)
    git('add', 'tool.sh', cwd=calc)
    git('commit', '-qm', 'task', cwd=calc)
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    lines = mutant_lines(calc)
    assert 'path: old.py' in lines, result.stdout + result.stderr
    assert 'path: tool.sh' in lines
    assert not (calc / 'old.py').exists()
    assert os.access(calc / 'tool.sh', os.X_OK)
    assert tree_is_head(calc)


def test_mutant_run_reverts_a_renamed_file(changed):
    repo, base = changed
    git('mv', 'half.py', 'halve.py', cwd=repo)
    (repo / 'test_half.py').write_text(TEST_HALF.replace('from half import', 'from halve import'))
    git('add', 'test_half.py', cwd=repo)
    git('commit', '-qm', 'rename', cwd=repo)
    make_mutant(repo, 1, *H, path='halve.py')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    lines = mutant_lines(repo)
    assert 'path: half.py' in lines, result.stdout + result.stderr
    assert 'path: halve.py' in lines
    assert not (repo / 'half.py').exists()
    assert tree_is_head(repo)


def test_mutant_run_reverts_a_path_with_a_space(calc):
    base = commit_files(calc, {'my mod.py': 'X = 1\n'}, 'base')
    commit_files(calc, {'my mod.py': 'X = 2\n'}, 'task')
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert 'path: my mod.py' in mutant_lines(calc), result.stdout + result.stderr
    assert tree_is_head(calc)


def test_mutant_run_lists_revert_ids_unescaped(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert 'passed test_param::test_p[a&b]' in mutant_lines(repo), result.stdout + result.stderr


def test_mutant_run_records_a_revert_with_no_report(changed):
    repo, base = changed
    commit_files(repo, {'conftest.py': 'import newmod\n'}, 'conftest')
    make_mutant(repo, 1, *H, path='half.py')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo)
    assert 'revert: ran, exit 4, no report' in lines
    assert 'newmod' in '\n'.join(run_section(lines, 'output: revert'))


def test_mutant_run_records_a_revert_that_times_out(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    env = {**PY_ENV, 'MUTANT_RUN_TIMEOUT': '2'}
    start = time.monotonic()
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *SLOW_REVERT, cwd=repo, env=env)
    elapsed = time.monotonic() - start
    assert 'revert: timeout after 2s' in mutant_lines(repo), result.stdout + result.stderr
    assert elapsed < 15
    assert (repo / 'half.py').read_text() == HALF_HEAD


def wait_for_the_applied_revert(repo, proc):
    # The marker is written before the revert is applied, so the marker alone
    # does not show that half.py divides again yet.
    marker = run_file(repo, 'mutant-active')
    deadline = time.monotonic() + REVERT_WAIT_SECONDS
    while time.monotonic() < deadline:
        try:
            if (marker.read_text().split('\n', 1)[0] == 'task-1-revert.patch'
                    and 'a / 2' in (repo / 'half.py').read_text()):
                return
        except FileNotFoundError:
            pass
        if proc.poll() is not None:
            pytest.fail('mutant-run ended before it applied the revert')
        time.sleep(0.05)
    os.killpg(proc.pid, signal.SIGKILL)
    pytest.fail('the revert was never applied')


def test_mutant_run_recovers_a_revert_a_killed_run_left_applied(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    proc = subprocess.Popen(
        [str(MUTANT_RUN), 'plan.md', '1', base, '--', *SLOW_REVERT],
        cwd=repo, env=PY_ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    wait_for_the_applied_revert(repo, proc)
    os.killpg(proc.pid, signal.SIGKILL)
    proc.wait(timeout=KILL_WAIT_SECONDS)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', 'true', cwd=repo, env=PY_ENV)
    note = 'note: reversed task-1-revert.patch, left applied by a killed run'
    assert note in mutant_lines(repo), result.stdout + result.stderr
    assert (repo / 'half.py').read_text() == HALF_HEAD
    assert not run_file(repo, 'mutant-active').exists()


# ── mutant-run: the revert, further shapes ───────────────────────────────

def test_mutant_run_keeps_each_project_config_name_at_head_and_reverts_look_alikes(calc):
    kept = ['uv.toml', 'setup.cfg', 'tox.ini', 'requirements.txt', 'docs/requirements.txt']
    look_alikes = ['app.cfg', 'local.ini', 'notes.txt', 'requirements.in', 'settings.toml']
    base = commit_files(calc, {p: stamp(p, 'base') for p in kept + look_alikes}, 'base')
    commit_files(calc, {p: stamp(p, 'task') for p in kept + look_alikes}, 'task')
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert path_lines(mutant_lines(calc)) == [f'path: {p}' for p in look_alikes]


def test_mutant_run_applies_the_revert_to_a_binary_file_and_unusual_names(calc):
    # Without --binary, git writes no binary patch that git apply takes.
    # Without :(literal), the pathspec a*.py also takes the test file
    # abc_test.py into the revert. Without -z, git quotes q"t.py.
    blob = bytes(range(256))
    base = commit_files(calc, {
        'blob.bin': blob, 'my mod.py': 'X = 1\n', 'a*.py': 'Y = 1\n', 'q"t.py': 'Z = 1\n',
        'abc_test.py': 'def test_y():\n    assert True\n',
    }, 'base')
    commit_files(calc, {
        'blob.bin': blob[::-1], 'my mod.py': 'X = 2\n', 'a*.py': 'Y = 2\n', 'q"t.py': 'Z = 2\n',
        'abc_test.py': 'def test_y():\n    assert 1\n',
    }, 'task')
    make_mutant(calc, 1, *A)
    cmd = ['sh', '-c', 'cat "my mod.py" "a*.py"; "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert 'revert: ran, exit 0, failed 0, not loaded 0, skipped 0, passed 3' in lines
    assert path_lines(lines) == ['path: a*.py', 'path: blob.bin', 'path: my mod.py', 'path: q"t.py']
    output = run_section(lines, 'output: revert')
    assert 'X = 1' in output
    assert 'Y = 1' in output
    assert b'abc_test.py' not in run_file(calc, 'task-1-revert.patch').read_bytes()
    assert (calc / 'blob.bin').read_bytes() == blob[::-1]
    assert tree_is_head(calc)


TEST_FIX = '''import pytest

from half import half


@pytest.fixture
def floored():
    assert half(3) == 1
    return 1


def test_floored(floored):
    assert floored == 1
'''
TEST_CHAIN = '''try:
    import newmod
except ImportError:
    raise RuntimeError('newmod is <missing> & gone')


def test_chained():
    assert newmod.g() == 1
'''
TEST_PLAIN = '''import pytest

try:
    import newmod
except ImportError:
    pytest.fail('newmod is gone', pytrace=False)


def test_plain():
    assert newmod.g() == 1
'''


def test_mutant_run_lists_each_outcome_with_its_message(changed):
    # A rewritten assert's message has no type, so the line restores it.
    # test_chain's error text has two E lines: the cause is the last one,
    # unescaped. test_plain's has none: the cause is the message attribute.
    repo, base = changed
    commit_files(repo, {'test_fix.py': TEST_FIX, 'test_chain.py': TEST_CHAIN, 'test_plain.py': TEST_PLAIN}, 'more')
    make_mutant(repo, 1, *H, path='half.py')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo)
    assert 'revert: ran, exit 1, failed 2, not loaded 3, skipped 1, passed 6' in lines
    assert run_section(lines, 'revert')[3:] == [
        'not loaded test_chain: RuntimeError: newmod is <missing> & gone',
        "not loaded test_newmod: ModuleNotFoundError: No module named 'newmod'",
        'not loaded test_plain: collection failure',
        'passed test_calc::test_add_small',
        'passed test_calc::test_add_large',
        'passed test_calc::test_neg',
        'failed test_fix::test_floored: failed on setup with "assert 1.5 == 1',
        'passed test_half::test_half_even',
        'failed test_half::test_half_floors: AssertionError: assert 1.5 == 1',
        'passed test_half::test_half_zero',
        'passed test_param::test_p[a&b]',
        "skipped test_skip::test_g_skip: could not import 'newmod': No module named 'newmod'",
    ]


TEST_MODSKIP = '''import pytest

newmod = pytest.importorskip('newmod')


def test_m():
    assert newmod.g() == 1
'''


def test_mutant_run_lists_a_module_level_skip_by_its_name(changed):
    # An importorskip at a file's top skips the whole file at collection.
    # pytest writes that case with no classname, so the line gives its name
    # alone, as a not loaded line does.
    repo, base = changed
    commit_files(repo, {'test_modskip.py': TEST_MODSKIP}, 'more')
    make_mutant(repo, 1, *H, path='half.py')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo)
    assert 'revert: ran, exit 1, failed 1, not loaded 1, skipped 2, passed 6' in lines
    assert 'skipped test_modskip: collection skipped' in run_section(lines, 'revert')


def test_mutant_run_lists_a_passed_case_that_has_a_body(changed):
    # A passed case with a property is no self-closing tag, so the reader
    # lists it at its closing tag.
    repo, base = changed
    commit_files(repo, {'test_prop.py': "def test_prop(record_property):\n    record_property('k', 'v')\n"}, 'more')
    make_mutant(repo, 1, *H, path='half.py')
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo)
    assert 'revert: ran, exit 1, failed 1, not loaded 1, skipped 1, passed 7' in lines
    assert 'passed test_prop::test_prop' in run_section(lines, 'revert')


# Settings in a user's git config that change what git diff writes: no a/ and
# b/ prefixes, colour codes, an external diff that fails, and a textconv
# driver that rewrites .py files.
DIFF_CONFIG = {
    'diff.noprefix': 'true',
    'color.ui': 'always',
    'diff.external': 'false',
    'diff.upper.textconv': 'sed s/return/RETURN/',
}


def config_env(env, settings):
    '''env with git config settings added through GIT_CONFIG_COUNT, as a user's global config would add them.'''
    added = {'GIT_CONFIG_COUNT': str(len(settings))}
    for i, (key, value) in enumerate(settings.items()):
        added[f'GIT_CONFIG_KEY_{i}'] = key
        added[f'GIT_CONFIG_VALUE_{i}'] = value
    return {**env, **added}


def test_mutant_run_builds_the_revert_patch_whatever_the_users_diff_config(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    # Untracked, so the tree stays clean: the textconv driver applies to .py files.
    (repo / '.git' / 'info' / 'attributes').write_text('*.py diff=upper\n')
    env = config_env(PY_ENV, DIFF_CONFIG)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo)
    assert 'revert: ran, exit 1, failed 1, not loaded 1, skipped 1, passed 6' in lines
    assert 'failed test_half::test_half_floors: AssertionError: assert 1.5 == 1' in lines


SCALE = 'def double(a):\n    return a * a\n\n\ndef triple(a):\n    return 3 * a\n'
TEST_SCALE = 'from scale import double\n\n\ndef test_double():\n    assert double(3) == 6\n'


def test_mutant_run_builds_the_revert_patch_whatever_the_users_diff_context(calc):
    # git apply refuses a hunk with no context lines unless it ends its file,
    # so the task's edit sits in the middle of scale.py.
    base = commit_files(calc, {'scale.py': SCALE}, 'base')
    commit_files(calc, {'scale.py': SCALE.replace('a * a', '2 * a'), 'test_scale.py': TEST_SCALE}, 'task')
    make_mutant(calc, 1, *A)
    # Set after make_mutant, whose git diff would read it too. The repository's
    # own config, which every git reads.
    git('config', 'diff.context', '0', cwd=calc)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    [revert] = [x for x in lines if x.startswith('revert: ')]
    assert revert == 'revert: ran, exit 1, failed 1, not loaded 0, skipped 0, passed 3'
    assert 'failed test_scale::test_double: AssertionError: assert 9 == 6' in lines
    assert tree_is_head(calc)


def test_mutant_run_reverts_a_nested_path_from_a_subdirectory(calc):
    # git apply run from sub/ would skip every path outside sub/ and report
    # success, so the revert must apply from the top.
    base = commit_files(calc, {'src/half.py': HALF, 'src/test_half.py': TEST_HALF_BASE}, 'base')
    commit_files(calc, {'src/half.py': HALF_HEAD, 'src/test_half.py': TEST_HALF}, 'task')
    (calc / 'sub').mkdir()
    make_mutant(calc, 1, *H, path='src/half.py')
    cmd = ['sh', '-c', 'cd .. && "$0" -m pytest -q -p no:cacheprovider src/test_half.py', sys.executable]
    result = run(MUTANT_RUN, '../plan.md', 1, base, '--', *cmd, cwd=calc / 'sub', env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert path_lines(lines) == ['path: src/half.py']
    assert 'revert: ran, exit 1, failed 1, not loaded 0, skipped 0, passed 2' in lines
    assert 'failed src.test_half::test_half_floors: AssertionError: assert 1.5 == 1' in lines
    assert tree_is_head(calc)


def test_mutant_run_lists_no_test_case_for_an_internal_error_on_the_revert(calc):
    # On the revert, the hook cannot import double, so pytest stops with an
    # internal error (exit 3) before any test runs. Its report holds one case,
    # pytest::internal, which is no test and must not read as one that passed.
    base = head_sha(calc)
    hook = 'def pytest_collection_modifyitems(items):\n    from calc import double\n'
    double = '\n\ndef double(a):\n    return 2 * a\n'
    commit_files(calc, {'calc.py': CALC + double, 'conftest.py': hook}, 'task')
    make_mutant(calc, 1, *A)
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert 'revert: ran, exit 3, failed 0, not loaded 0, skipped 0, passed 0' in lines
    patch = run_file(calc, 'task-1-revert.patch')
    assert run_section(lines, 'revert') == ['path: calc.py', f'sha256: {patch_sha(patch)}']


def test_mutant_run_never_loads_revert_bytecode_cached_before_its_baseline(changed):
    # A .pyc of BASE's half.py, left by someone who ran the old code by hand,
    # would make the baseline run the old code and fail. Mutant 1 edits calc.py,
    # so only the revert's path list names half.py for the purge.
    repo, base = changed
    ignore_pycache(repo)
    make_mutant(repo, 1, *A)
    (repo / 'half.py').write_text(HALF)
    made = run(
        sys.executable, '-m', 'compileall', '-q', '--invalidation-mode', 'unchecked-hash', 'half.py',
        cwd=repo, env=PYCACHE_ENV,
    )
    assert made.returncode == 0, made.stdout + made.stderr
    git('checkout', '--', 'half.py', cwd=repo)
    assert list(repo.glob('__pycache__/half*.pyc'))
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST_ALL, cwd=repo, env=PYCACHE_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'failed test_half::test_half_floors: AssertionError: assert 1.5 == 1' in mutant_lines(repo)


def test_mutant_run_records_a_revert_that_does_not_apply(calc):
    base = commit_files(calc, {'old.py': 'OLD = 1\n'}, 'base')
    git('rm', '-q', 'old.py', cwd=calc)
    git('commit', '-qm', 'task', cwd=calc)
    make_mutant(calc, 1, *A)
    # The command leaves an untracked old.py where the revert must put BASE's.
    cmd = ['sh', '-c', 'echo stray > old.py; "$0" -m pytest -q -p no:cacheprovider test_calc.py', sys.executable]
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    line = 'revert: not applied: does not apply'
    assert line in lines
    patch = run_file(calc, 'task-1-revert.patch')
    assert run_section(lines, 'revert') == ['path: old.py', f'sha256: {patch_sha(patch)}']
    assert '--- output: revert ---' not in lines
    assert result.stdout.splitlines()[-2] == line


def test_mutant_run_writes_the_revert_line_after_the_note(calc):
    p1 = make_mutant(calc, 1, *A)
    # What a run killed with mutant 1 applied leaves behind.
    git('apply', p1, cwd=calc)
    run_file(calc, 'mutant-active').write_text('task-1-mutant-1.patch\n' + p1.read_text())
    result = run(MUTANT_RUN, 'plan.md', 1, head_sha(calc), '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert mutant_lines(calc)[5:8] == [
        'result: caught 1, survived 0, invalid 0',
        'note: reversed task-1-mutant-1.patch, left applied by a killed run',
        'revert: none: no file outside the tests and the project config changed',
    ]


def test_mutant_run_overwrites_the_revert_patch_on_its_next_run(calc):
    # The second run's HEAD has moved, so only a fresh patch applies to it.
    base = head_sha(calc)
    double = '\n\ndef double(a):\n    return 2 * a\n'
    commit_files(calc, {'calc.py': CALC + double}, 'task')
    make_mutant(calc, 1, *A)
    first = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert first.returncode == 0, first.stdout + first.stderr
    commit_files(calc, {'calc.py': CALC + double + '\n\ndef triple(a):\n    return 3 * a\n'}, 'fix')
    second = run(MUTANT_RUN, 'plan.md', 1, base, '--', *PYTEST, cwd=calc, env=PY_ENV)
    assert second.returncode == 0, second.stdout + second.stderr
    lines = mutant_lines(calc, 'task-1-mutants-2.log')
    assert 'revert: ran, exit 0, failed 0, not loaded 0, skipped 0, passed 3' in lines
    patch = run_file(calc, 'task-1-revert.patch')
    assert run_section(lines, 'revert')[:2] == ['path: calc.py', f'sha256: {patch_sha(patch)}']
    assert b'triple' in patch.read_bytes()


def test_mutant_run_stops_when_the_revert_run_changes_a_tracked_file(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    cmd = [
        'sh', '-c', 'grep -q "a / 2" half.py && echo "# touched" >> calc.py; "$0" -m pytest -q -p no:cacheprovider',
        sys.executable,
    ]
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *cmd, cwd=repo, env=PY_ENV)
    assert result.returncode == 2, result.stdout + result.stderr
    assert 'tracked files differ from HEAD after reversing task-1-revert.patch' in result.stderr
    assert 'calc.py' in result.stderr.splitlines()
    assert no_mutant_run_file(repo)
    assert not run_file(repo, 'mutant-active').exists()


def test_mutant_run_reverts_a_rename_that_git_detects_as_one(calc):
    # The plan's rename test changes most of a two-line file, which git never
    # pairs as a rename. Here it does, so only --no-renames lists both paths.
    body = ''.join(f'def f{i}():\n    return {i}\n\n\n' for i in range(10))
    base = commit_files(calc, {'mod.py': body}, 'base')
    git('mv', 'mod.py', 'renamed.py', cwd=calc)
    (calc / 'renamed.py').write_text(body.replace('return 9\n', 'return 90\n'))
    git('add', 'renamed.py', cwd=calc)
    git('commit', '-qm', 'task', cwd=calc)
    assert git('diff', '-M', '--name-status', base, 'HEAD', cwd=calc).stdout.startswith('R')
    make_mutant(calc, 1, *A)
    cmd = [
        'sh', '-c',
        'test -f mod.py && echo has-mod; test -e renamed.py || echo no-renamed; '
        '"$0" -m pytest -q -p no:cacheprovider test_calc.py',
        sys.executable,
    ]
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *cmd, cwd=calc, env=PY_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(calc)
    assert path_lines(lines) == ['path: mod.py', 'path: renamed.py']
    assert 'revert: ran, exit 0, failed 0, not loaded 0, skipped 0, passed 3' in lines
    output = run_section(lines, 'output: revert')
    assert 'has-mod' in output
    assert 'no-renamed' in output
    assert not (calc / 'mod.py').exists()
    assert tree_is_head(calc)


def test_mutant_run_builds_the_revert_after_the_last_mutant(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    # Hangs while mutant 1 is applied.
    slow_mutant = ['sh', '-c', 'grep -q "a // 3" half.py && sleep 30; "$0" -m pytest -q -p no:cacheprovider', sys.executable]
    proc = subprocess.Popen(
        [str(MUTANT_RUN), 'plan.md', '1', base, '--', *slow_mutant],
        cwd=repo, env=PY_ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    marker = run_file(repo, 'mutant-active')
    deadline = time.monotonic() + REVERT_WAIT_SECONDS
    while time.monotonic() < deadline:
        try:
            if (marker.read_text().split('\n', 1)[0] == 'task-1-mutant-1.patch'
                    and 'a // 3' in (repo / 'half.py').read_text()):
                break
        except FileNotFoundError:
            pass
        if proc.poll() is not None:
            pytest.fail('mutant-run ended before it applied mutant 1')
        time.sleep(0.05)
    else:
        os.killpg(proc.pid, signal.SIGKILL)
        pytest.fail('mutant 1 was never applied')
    built = run_file(repo, 'task-1-revert.patch').exists()
    os.killpg(proc.pid, signal.SIGKILL)
    proc.wait(timeout=KILL_WAIT_SECONDS)
    assert not built


def test_mutant_run_keeps_its_exit_status_when_the_revert_times_out(changed):
    repo, base = changed
    make_mutant(repo, 1, *H, path='half.py')
    env = {**PY_ENV, 'MUTANT_RUN_TIMEOUT': '2'}
    result = run(MUTANT_RUN, 'plan.md', 1, base, '--', *SLOW_REVERT, cwd=repo, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = mutant_lines(repo)
    assert 'result: caught 1, survived 0, invalid 0' in lines
    patch = run_file(repo, 'task-1-revert.patch')
    assert run_section(lines, 'revert') == ['path: half.py', 'path: newmod.py', f'sha256: {patch_sha(patch)}']
    assert '--- output: revert ---' in lines
