'''Tests for plan_check.py — the plan review-surface check (plans built in tmp_path).'''
from __future__ import annotations

from pathlib import Path

import pytest

from plan_check import (
    OUTLINE_WORD_CAP,
    Slice,
    check_plan,
    main,
    outline_section,
    patch_paths,
    slices,
    task_sections,
)

HEADER = '''# Demo Implementation Plan

**Goal:** A demo.

**Spec:** none
'''

OUTLINE = '''## Outline

1. First change  (Task 1)
   Check: the first thing shows
   Needs you: none
2. Second change  (Tasks 2-3)
   Check: the second thing shows
   Needs you: approve the copy patch

**Scope:** in: demo · out: nothing else
'''

REST = '''## Open for plan review

None.

## Global Constraints

- Python 3.

## Decisions

None.

---
'''


def task(task_id: str, body: str = '- [ ] **Step 1: Do it.**\n') -> str:
    return f'### Task {task_id}: Thing {task_id}\n\n{body}\n'


TASKS = task('1') + task('2') + task('3')


def plan_text(outline: str = OUTLINE, tasks: str = TASKS, rest: str = REST) -> str:
    return f'{HEADER}\n{outline}\n{rest}\n{tasks}'


def write_plan(tmp_path: Path, text: str, name: str = '130-demo.md') -> Path:
    plans = tmp_path / 'specs' / 'plans'
    plans.mkdir(parents=True, exist_ok=True)
    path = plans / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


def run_check(path: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, list[str]]:
    code = main(['check', str(path)])
    return code, capsys.readouterr().out.splitlines()


def run_lint(root: Path, above: str, capsys: pytest.CaptureFixture[str]) -> tuple[int, list[str]]:
    code = main(['lint', '--above', above, '--root', str(root)])
    return code, capsys.readouterr().out.splitlines()


def kinds(lines: list[str], kind: str) -> list[str]:
    return [line for line in lines if line.startswith(f'{kind}:')]


def outline_of_words(n: int) -> str:
    '''An Outline section whose body holds exactly n words (whitespace-split).'''
    base = '1. Change  (Tasks 1-3)\n   Check: it shows\n   Needs you: none\n'
    pad = n - len(base.split())
    assert pad > 0
    return f'## Outline\n\n{base}\n{" ".join(["word"] * pad)}\n'


def git_patch(*paths: str) -> str:
    out = []
    for p in paths:
        out += [
            f'diff --git a/{p} b/{p}',
            'index 1111111..2222222 100644',
            f'--- a/{p}',
            f'+++ b/{p}',
            '@@ -1,2 +1,2 @@',
            ' keep',
            '-old',
            '+new',
        ]
    return '\n'.join(out) + '\n'


# --- check: the clean case ---------------------------------------------------------------


def test_clean_plan_passes(tmp_path, capsys):
    code, lines = run_check(write_plan(tmp_path, plan_text()), capsys)
    assert code == 0, lines
    assert kinds(lines, 'fail') == []
    assert kinds(lines, 'warn') == []
    assert len([ln for ln in lines if ln.startswith('info: outline ')]) == 1
    task_lines = [ln for ln in lines if ln.startswith('info: task ')]
    assert [ln.split()[2] for ln in task_lines] == ['1', '2', '3']


def test_info_lines_give_word_counts(tmp_path, capsys):
    body = 'alpha beta gamma\n'
    text = plan_text(outline=outline_of_words(50), tasks=task('1', body) + task('2') + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    assert 'info: outline 50 words' in lines
    # The heading "### Task 1: Thing 1" is 5 words, the body 3.
    assert 'info: task 1 8 words' in lines


# --- the Outline cap ---------------------------------------------------------------------


def test_outline_cap_is_400():
    assert OUTLINE_WORD_CAP == 400


def test_outline_over_cap_fails(tmp_path, capsys):
    over = write_plan(tmp_path, plan_text(outline=outline_of_words(OUTLINE_WORD_CAP + 1)), '130-over.md')
    code, lines = run_check(over, capsys)
    assert code == 1
    assert any('outline' in ln.lower() and str(OUTLINE_WORD_CAP + 1) in ln for ln in kinds(lines, 'fail')), lines

    at = write_plan(tmp_path, plan_text(outline=outline_of_words(OUTLINE_WORD_CAP)), '131-at.md')
    code, lines = run_check(at, capsys)
    assert code == 0, lines
    assert kinds(lines, 'fail') == []


def test_outline_cap_boundary_literal(tmp_path, capsys):
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline_of_words(400)), '130-a.md'), capsys)
    assert code == 0, lines
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline_of_words(401)), '131-b.md'), capsys)
    assert code == 1, lines


def test_outline_cap_counts_scope_block(tmp_path, capsys):
    base = outline_of_words(395)
    outline = base + '\n**Scope:** in: one two three · out: four five six\n'
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 1, lines


# --- slices ------------------------------------------------------------------------------


def test_slice_without_check_fails(tmp_path, capsys):
    outline = OUTLINE.replace('   Check: the second thing shows\n', '')
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert any('slice 2' in ln and 'Check:' in ln for ln in fails), lines
    assert not any('slice 1' in ln for ln in fails), lines


def test_task_in_no_slice_fails(tmp_path, capsys):
    text = plan_text(tasks=TASKS + task('4'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert any('task 4' in ln for ln in fails), lines
    assert not any('task 1 ' in ln or 'task 2 ' in ln or 'task 3 ' in ln for ln in fails), lines


def test_missing_needs_you_warns(tmp_path, capsys):
    outline = OUTLINE.replace('   Needs you: none\n', '')
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 0, lines
    warns = kinds(lines, 'warn')
    assert any('slice 1' in ln and 'Needs you:' in ln for ln in warns), lines
    assert kinds(lines, 'fail') == []


def test_slice_without_change_fails(tmp_path, capsys):
    outline = OUTLINE.replace('1. First change  (Task 1)', '1. (Task 1)')
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 1
    assert any('slice 1' in ln for ln in kinds(lines, 'fail')), lines


def test_slice_naming_no_tasks_fails(tmp_path, capsys):
    outline =OUTLINE.replace('1. First change  (Task 1)', '1. First change').replace(
        '(Tasks 2-3)', '(Tasks 1-3)')
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert any('slice 1' in ln and 'task' in ln for ln in fails), lines


def test_outline_with_no_slices_fails(tmp_path, capsys):
    outline = '## Outline\n\nSome prose and no slices.\n'
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 1
    assert any('task 1' in ln for ln in kinds(lines, 'fail')), lines


def test_check_and_needs_lines_wrap(tmp_path, capsys):
    outline = '''## Outline

1. First change  (Tasks 1-3)
   Check: a long line that wraps
   onto a second indented line
   Needs you: approve the cases and
   the cost cap

**Scope:** in: x
'''
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 0, lines
    assert kinds(lines, 'warn') == []


def test_wrapped_number_is_not_a_slice():
    outline = '''1. First change  (Task 1)
   Check: passes in 4
   5. of 5 reps
   Needs you: none
'''
    got = slices(outline)
    assert [s.number for s in got] == [1]
    assert got[0].has_check and got[0].has_needs


def test_task_group_on_wrapped_change_line():
    outline = '''1. A change whose line wraps
   (Tasks 1, 2)
   Check: x
   Needs you: none
'''
    got = slices(outline)
    assert got == [Slice(1, 'A change whose line wraps', ['1', '2'], True, True)]


def test_slices_function_shape():
    got = slices(OUTLINE.split('\n', 1)[1])
    assert got == [
        Slice(1, 'First change', ['1'], True, True),
        Slice(2, 'Second change', ['2', '3'], True, True),
    ]


def test_slice_ended_by_unindented_line():
    outline = '''1. First change  (Task 1)
Check: not indented, so not this slice's line
'''
    got = slices(outline)
    assert got[0].has_check is False
    after_prose = '''1. First change  (Task 1)
Prose that ends the slice.
   Check: indented, but after the prose
'''
    got = slices(after_prose)
    assert got == [Slice(1, 'First change', ['1'], False, False)]


def test_letter_task_ids_in_slice(tmp_path, capsys):
    outline = '''## Outline

1. First  (Tasks 1-3)
   Check: x
   Needs you: none
2. Second  (Tasks 6, 6b)
   Check: y
   Needs you: none
'''
    tasks = task('1') + task('2') + task('3') + task('6') + task('6b')
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline, tasks=tasks)), capsys)
    assert code == 0, lines
    assert slices(outline_section(plan_text(outline=outline, tasks=tasks)))[1].tasks == ['6', '6b']
    assert slices(outline_section(plan_text(outline=outline, tasks=tasks)))[0].tasks == ['1', '2', '3']


def test_dotted_task_ids_in_slice(tmp_path, capsys):
    outline = '''## Outline

1. First  (Tasks 2.1, 3)
   Check: x
   Needs you: none
2. Second  (Task 1)
   Check: y
   Needs you: none
'''
    tasks = task('1') + task('2.1') + task('3')
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline, tasks=tasks)), capsys)
    assert code == 0, lines


def test_task_6_does_not_cover_6b(tmp_path, capsys):
    outline = OUTLINE.replace('(Tasks 2-3)', '(Tasks 2-3, 6)')
    tasks = TASKS + task('6') + task('6b')
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline, tasks=tasks)), capsys)
    assert code == 1
    assert any('task 6b' in ln for ln in kinds(lines, 'fail')), lines


def test_decision_bullet_in_outline_fails(tmp_path, capsys):
    outline = OUTLINE + '\n- **D1** (owner, plan review, 2026-12-11): x. Applied in: Task 1.\n'
    code, lines = run_check(write_plan(tmp_path, plan_text(outline=outline)), capsys)
    assert code == 1
    assert any('D1' in ln for ln in kinds(lines, 'fail')), lines


def test_decision_bullet_in_decisions_passes(tmp_path, capsys):
    rest = REST.replace('## Decisions\n\nNone.', '## Decisions\n\n- **D1** (owner, plan review, 2026-12-11): x.')
    code, lines = run_check(write_plan(tmp_path, plan_text(rest=rest)), capsys)
    assert code == 0, lines


# --- Outline position and headings -------------------------------------------------------


def test_outline_not_first_fails(tmp_path, capsys):
    text = f'{HEADER}\n## Global Constraints\n\n- x.\n\n{OUTLINE}\n{TASKS}'
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert any('Outline' in ln and 'Global Constraints' in ln for ln in fails), lines


def test_no_outline_fails(tmp_path, capsys):
    text = f'{HEADER}\n{REST}\n{TASKS}'
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 1
    assert any('Outline' in ln for ln in kinds(lines, 'fail')), lines
    assert outline_section(text) is None


def test_title_and_fenced_heading_before_outline_are_not_first(tmp_path, capsys):
    text = f'{HEADER}\n```markdown\n## Not a section\n```\n\n{OUTLINE}\n{REST}\n{TASKS}'
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines


def test_fenced_headings_ignored(tmp_path, capsys):
    body = '''- [ ] **Step 1: Write the brief.**

```markdown
## Not a section
### Task 9: Not a task
```

More of task 1.
'''
    text = plan_text(tasks=task('1', body) + task('2') + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    sections = task_sections(text)
    assert list(sections) == ['1', '2', '3']
    assert 'More of task 1.' in sections['1']
    assert not any('task 9' in ln for ln in lines), lines


def test_tilde_fence_hides_headings(tmp_path, capsys):
    body = '~~~\n### Task 9: Not a task\n```\n### Task 8: Still not\n~~~\n\nAfter.\n'
    text = plan_text(tasks=task('1', body) + task('2') + task('3'))
    sections = task_sections(text)
    assert list(sections) == ['1', '2', '3']
    assert 'After.' in sections['1']


def test_long_backtick_fence_holds_short_fence(tmp_path, capsys):
    body = '````markdown\n```\n### Task 9: Not a task\n```\n````\n\nAfter.\n'
    text = plan_text(tasks=task('1', body) + task('2') + task('3'))
    sections = task_sections(text)
    assert list(sections) == ['1', '2', '3']
    assert 'After.' in sections['1']


def test_fenced_heading_inside_outline_does_not_end_it(tmp_path, capsys):
    outline = OUTLINE.replace('**Scope:**', '```\n## Inside\n```\n\n**Scope:**')
    got = outline_section(plan_text(outline=outline))
    assert got is not None and '**Scope:**' in got


def test_outline_section_ends_at_next_section():
    got = outline_section(plan_text())
    assert got is not None
    assert '**Scope:**' in got
    assert 'Open for plan review' not in got
    assert not got.lstrip().startswith('## Outline')


def test_task_section_ends_at_shallower_heading():
    text = plan_text(tasks=TASKS + '## Verification\n\nAfter all tasks.\n')
    assert 'After all tasks.' not in task_sections(text)['3']


def test_task_heading_needs_a_digit():
    text = plan_text(tasks=TASKS.replace('### Task 2: Thing 2', '### Task Overview'))
    assert list(task_sections(text)) == ['1', '3']


# --- words per task and copy blocks ------------------------------------------------------


def body_of_words(n: int) -> str:
    # The heading "### Task 1: Thing 1" adds 5 words.
    return ' '.join(['word'] * (n - 5)) + '\n'


def test_task_over_1000_words_warns(tmp_path, capsys):
    text = plan_text(tasks=task('1', body_of_words(1001)) + task('2') + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    assert 'info: task 1 1001 words' in lines
    assert any('task 1' in ln for ln in kinds(lines, 'warn')), lines


def test_task_at_1000_words_does_not_warn(tmp_path, capsys):
    text = plan_text(tasks=task('1', body_of_words(1000)) + task('2') + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    assert 'info: task 1 1000 words' in lines
    assert kinds(lines, 'warn') == []


def test_copy_block_warns(tmp_path, capsys):
    body = '**Old:** the old sentence.\n\n**New:** the new sentence.\n'
    text = plan_text(tasks=task('1') + task('2', body) + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    warns = kinds(lines, 'warn')
    assert any('task 2' in ln for ln in warns), lines
    assert not any('task 1' in ln or 'task 3' in ln for ln in warns), lines


@pytest.mark.parametrize('old, new', [
    ('Before: a', 'After: b'),
    ('Current: a', 'Replace with: b'),
    ('  **Old**: a', '  **Replace with**: b'),
])
def test_copy_block_word_forms_warn(tmp_path, capsys, old, new):
    text = plan_text(tasks=task('1', f'{old}\n{new}\n') + task('2') + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    assert any('task 1' in ln for ln in kinds(lines, 'warn')), lines


def test_diff_fence_warns(tmp_path, capsys):
    body = '```diff\n-old\n+new\n```\n'
    text = plan_text(tasks=task('1', body) + task('2') + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    assert any('task 1' in ln for ln in kinds(lines, 'warn')), lines


@pytest.mark.parametrize('body', [
    'Old: only the old half.\n',
    'New: only the new half.\n',
    'Current behavior stays.\nNew tests run.\n',
    '```python\nx = 1\n```\n',
])
def test_no_copy_block_no_warning(tmp_path, capsys, body):
    text = plan_text(tasks=task('1', body) + task('2') + task('3'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    assert kinds(lines, 'warn') == []


# --- copy patches ------------------------------------------------------------------------


PATCH_OUTLINE = '''## Outline

1. Everything  (Tasks 1-3)
   Check: x
   Needs you: none
'''


def test_patch_paths_reads_git_headers(tmp_path):
    patch = tmp_path / 'p.patch'
    text = git_patch('a.md', 'dir/b.md') + (
        'diff --git a/new.md b/new.md\nnew file mode 100644\nindex 0000000..3333333\n'
        '--- /dev/null\n+++ b/new.md\n@@ -0,0 +1,2 @@\n+x\n+----\n'
        '--- c.md\n'
    )
    patch.write_text(text, encoding='utf-8')
    assert patch_paths(patch) == {'a.md', 'dir/b.md', 'new.md'}


def test_patch_paths_reads_renames(tmp_path):
    patch = tmp_path / 'p.patch'
    patch.write_text(
        'diff --git a/old.md b/moved.md\nsimilarity index 100%\nrename from old.md\nrename to moved.md\n',
        encoding='utf-8')
    assert patch_paths(patch) == {'old.md', 'moved.md'}


def test_patch_touched_early_fails(tmp_path, capsys):
    tasks = (task('1') + task('2', '**Files:**\n- Modify: a.md\n')
             + task('3', '- [ ] **Step 1: Apply** `git apply specs/plans/130-copy.patch`.\n'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert any('130-copy.patch' in ln and 'task 2' in ln and 'a.md' in ln for ln in fails), lines


def test_patch_touched_early_by_create_fails(tmp_path, capsys):
    tasks = (task('1', '**Files:**\n- Create: `a.md`, `other.md`\n') + task('2')
             + task('3', 'Apply `130-copy.patch`.\n'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 1
    assert any('task 1' in ln and 'a.md' in ln for ln in kinds(lines, 'fail')), lines


def test_patch_path_in_parentheses_is_not_a_file(tmp_path, capsys):
    tasks = (task('1') + task('2', '- Modify: `b.md` (cut on `a.md`)\n')
             + task('3', 'Apply `130-copy.patch`.\n'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_patch_line_suffix_dropped(tmp_path, capsys):
    tasks = (task('1') + task('2', '- Modify: `a.md:12-20`\n')
             + task('3', 'Apply `130-copy.patch`.\n'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 1, lines


def test_patch_matches_full_path_not_basename(tmp_path, capsys):
    tasks = (task('1') + task('2', '- Modify: `x/SKILL.md`\n')
             + task('3', 'Apply `130-copy.patch`.\n'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('y/SKILL.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_later_task_may_modify_patched_file(tmp_path, capsys):
    tasks = (task('1', 'Apply `130-copy.patch`.\n') + task('2', '- Modify: a.md\n') + task('3'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_patch_own_task_modify_line_is_fine(tmp_path, capsys):
    tasks = task('1') + task('2') + task('3', '- Modify: `a.md` (by `130-copy.patch`)\n')
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_fenced_modify_line_is_not_a_file(tmp_path, capsys):
    tasks = (task('1') + task('2', '```markdown\n- Modify: a.md\n```\n')
             + task('3', 'Apply `130-copy.patch`.\n'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_earlier_patch_task_exempt(tmp_path, capsys):
    tasks = (task('1')
             + task('2', '- Modify: a.md (by `130-copy-one.patch`)\n\nApply `130-copy-one.patch`.\n')
             + task('3', 'Apply `130-copy-two.patch`.\n'))
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy-one.patch').write_text(git_patch('a.md'), encoding='utf-8')
    (path.parent / '130-copy-two.patch').write_text(git_patch('a.md', 'b.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_patch_no_task_fails(tmp_path, capsys):
    rest = REST.replace('- Python 3.', '- Python 3. Patches: `130-copy.patch`.')
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, rest=rest))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 1
    assert any('130-copy.patch' in ln for ln in kinds(lines, 'fail')), lines


def test_patch_name_must_match_whole(tmp_path, capsys):
    tasks = task('1') + task('2') + task('3', 'Apply `130-copy-two.patch`.\n')
    path = write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks))
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    (path.parent / '130-copy-two.patch').write_text(git_patch('b.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert any('130-copy.patch' in ln for ln in fails), lines
    assert not any('130-copy-two.patch' in ln for ln in fails), lines


def test_other_plan_patch_is_not_this_plans(tmp_path, capsys):
    path = write_plan(tmp_path, plan_text(), '13-demo.md')
    (path.parent / '130-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_check_accepts_any_filename(tmp_path, capsys):
    path = tmp_path / 'rep-1-reply.md'
    path.write_text(plan_text(), encoding='utf-8')
    code, lines = run_check(path, capsys)
    assert code == 0, lines


def test_check_missing_file_is_usage_error(tmp_path, capsys):
    code = main(['check', str(tmp_path / 'nope.md')])
    assert code == 2


def test_check_plan_returns_lines(tmp_path):
    lines = check_plan(write_plan(tmp_path, plan_text()))
    assert all(ln.split(':', 1)[0] in {'fail', 'warn', 'info'} for ln in lines)
    assert any(ln.startswith('info: outline ') for ln in lines)


# --- lint --------------------------------------------------------------------------------


def test_lint_skips_low_ids_and_other_files(tmp_path, capsys):
    bad = f'{HEADER}\n{REST}\n{TASKS}'  # no Outline: fails when checked
    write_plan(tmp_path, bad, '127-mine.md')
    write_plan(tmp_path, bad, '12-low.md')
    write_plan(tmp_path, bad, 'README.md')
    write_plan(tmp_path, bad, 'x-130-notes.md')
    write_plan(tmp_path, bad, '130-notes.txt')
    write_plan(tmp_path, bad, 'completed/131-done.md')
    write_plan(tmp_path, plan_text(), '128-good.md')
    code, lines = run_lint(tmp_path, '127', capsys)
    assert code == 0, lines
    assert kinds(lines, 'fail') == []


def test_lint_fails_a_plan_above_the_cutoff(tmp_path, capsys):
    write_plan(tmp_path, f'{HEADER}\n{REST}\n{TASKS}', '128-bad.md')
    write_plan(tmp_path, plan_text(), '129-good.md')
    code, lines = run_lint(tmp_path, '127', capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert fails and all('128-bad.md' in ln for ln in fails), lines


def test_lint_reports_leftover_patch(tmp_path, capsys):
    write_plan(tmp_path, plan_text(), '129-good.md')
    plans = tmp_path / 'specs' / 'plans'
    (plans / '130-x.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_lint(tmp_path, '127', capsys)
    assert code == 1
    assert any('130-x.patch' in ln for ln in kinds(lines, 'fail')), lines


def test_lint_leftover_patch_below_cutoff_reported(tmp_path, capsys):
    write_plan(tmp_path, plan_text(), 'completed/120-done.md')
    (tmp_path / 'specs' / 'plans' / '120-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_lint(tmp_path, '127', capsys)
    assert code == 1
    assert any('120-copy.patch' in ln for ln in kinds(lines, 'fail')), lines


def test_lint_patch_beside_its_plan_is_fine(tmp_path, capsys):
    tasks = task('1') + task('2') + task('3', 'Apply `120-copy.patch`.\n')
    write_plan(tmp_path, plan_text(outline=PATCH_OUTLINE, tasks=tasks), '120-live.md')
    (tmp_path / 'specs' / 'plans' / '120-copy.patch').write_text(git_patch('a.md'), encoding='utf-8')
    (tmp_path / 'specs' / 'plans' / 'notes.patch').write_text(git_patch('a.md'), encoding='utf-8')
    code, lines = run_lint(tmp_path, '127', capsys)
    assert code == 0, lines


def test_lint_without_plans_dir_is_usage_error(tmp_path, capsys):
    assert main(['lint', '--above', '127', '--root', str(tmp_path)]) == 2


def test_usage_error_exits_2():
    with pytest.raises(SystemExit) as raised:
        main(['lint'])
    assert raised.value.code == 2
    with pytest.raises(SystemExit) as raised:
        main(['lint', '--above', 'x'])
    assert raised.value.code == 2


# --- slices naming tasks the plan lacks ----------------------------------------------------


def test_slice_names_missing_task_fails(tmp_path, capsys):
    outline = '''## Outline

1. First  (Tasks 1-3)
   Check: x
   Needs you: none
2. Second  (Task 4b)
   Check: y
   Needs you: none
'''
    text = plan_text(outline=outline, tasks=task('1') + task('2'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 1
    fails = kinds(lines, 'fail')
    assert 'fail: slice 1 names task 3, which the plan does not have' in fails, lines
    assert 'fail: slice 2 names task 4b, which the plan does not have' in fails, lines
    assert not any('names task 1,' in ln or 'names task 2,' in ln for ln in fails), lines


def test_slice_naming_existing_letter_tasks_passes(tmp_path, capsys):
    outline = '''## Outline

1. First  (Tasks 1-2, 2b)
   Check: x
   Needs you: none
'''
    text = plan_text(outline=outline, tasks=task('1') + task('2') + task('2b'))
    code, lines = run_check(write_plan(tmp_path, text), capsys)
    assert code == 0, lines
    assert kinds(lines, 'fail') == []
