#!/usr/bin/env python3
# /// script
# requires-python = '>=3.11'
# dependencies = []
# ///
'''Check a plan's review surface: its Outline, its tasks and its copy patches.

Run from the repo root:

    uv run <this-skill-dir>/scripts/plan_check.py check PLAN
    uv run <this-skill-dir>/scripts/plan_check.py lint --above ID [--root DIR]

``check`` reads one plan. It fails when the plan has no ``## Outline``, when the
Outline is not the plan's first ``## `` section, when the Outline holds more than
OUTLINE_WORD_CAP words, when a slice lacks its change line, its tasks or its
``Check:`` line, when a task belongs to no slice, or when the Outline holds a
``- **D<n>**`` decision bullet. It warns on a slice with no ``Needs you:`` line,
on a task over TASK_WORD_WARN words, and on a task body that holds a copy block
(a fenced ``diff`` block, or both an ``Old``/``Before``/``Current`` line and a
``New``/``After``/``Replace with`` line). It prints ``info: outline <n> words``
and one ``info: task <id> <n> words`` per task.

A slice is a numbered line at column 0 under the Outline, with its indented
``Check:`` and ``Needs you:`` lines. Its tasks are the ``(Task …)`` group at the
end of its change line: ids split by commas, with ``a-b`` ranges of integers.
Task headings use task-brief's grammar ("Task", then an id with a digit), and
fences follow CommonMark backtick and tilde runs: nothing inside a fence is a
heading, a slice or a file line.

When the plan's filename is ``<id>-<name>.md``, each ``<id>-*.patch`` beside it is
one of its copy patches. A patch's task is the first task whose body names the
patch file, and a patch that no task names fails. No task before the patch's
task may name a file the patch touches on its ``- Create:`` or ``- Modify:``
lines, except a task that applies an earlier patch.

``lint`` runs ``check`` on each plan ``<id>-<name>.md`` directly under
``specs/plans/`` whose id is above ID, and skips every other file. It also fails
on each ``<id>-*.patch`` there with no ``<id>-*.md`` beside it: its plan has
retired, and the patch should have moved with it.

Exit 0 on a pass, 1 on any ``fail:`` line, 2 on a usage error.
'''

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

OUTLINE_WORD_CAP = 400
TASK_WORD_WARN = 1000
USAGE_ERROR = 2

PLAN_RE = re.compile(r'^(?P<id>\d+)-(?P<name>.+)\.md$')
PATCH_RE = re.compile(r'^(?P<id>\d+)-.+\.patch$')
FENCE_RE = re.compile(r'^\s*(?P<fence>`{3,}|~{3,})(?P<info>.*)$')
HEADING_RE = re.compile(r'^(?P<hashes>#+)[ \t]+(?P<title>.*?)[ \t]*$')
TASK_HEADING_RE = re.compile(r'^#+[ \t]+Task[ \t]+(?P<id>[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*)')
SLICE_RE = re.compile(r'^(?P<number>\d+)\.[ \t]+(?P<change>.*)$')
TASK_GROUP_RE = re.compile(r'\(Tasks?[ \t]+(?P<ids>[^()]*)\)\s*$')
RANGE_RE = re.compile(r'^(?P<start>\d+)\s*[-–]\s*(?P<end>\d+)$')
CHECK_RE = re.compile(r'^\s+Check:')
NEEDS_RE = re.compile(r'^\s+Needs you:')
# As history_entry.py reads a decision.
DECISION_RE = re.compile(r'^- \*\*(?P<id>D\d+)\*\*')
OLD_COPY_RE = re.compile(r'^\s*(?:\*\*)?(?:Old|Before|Current)(?:\*\*)?:')
NEW_COPY_RE = re.compile(r'^\s*(?:\*\*)?(?:New|After|Replace with)(?:\*\*)?:')
FILES_LINE_RE = re.compile(r'^\s*- (?:Create|Modify)\b[^:]*:(?P<rest>.*)$')
SPAN_OR_PAREN_RE = re.compile(r'(?P<ticks>`+)(?P<span>.+?)(?P=ticks)|[()]')
PAREN_RE = re.compile(r'\([^()]*\)')
LINE_SUFFIX_RE = re.compile(r':\d+(?:-\d+)?$')
DIFF_GIT_RE = re.compile(r'^diff --git a/(?P<a>\S+) b/(?P<b>\S+)$')


@dataclass
class Slice:
    number: int
    change: str
    tasks: list[str]
    has_check: bool
    has_needs: bool


def fenced(lines: list[str]) -> list[bool]:
    '''For each line, whether it is a fence line or lies inside a fence.'''
    flags = []
    fence = ''
    for line in lines:
        m = FENCE_RE.match(line)
        if fence:
            flags.append(True)
            if m and m['fence'][0] == fence[0] and len(m['fence']) >= len(fence) and not m['info'].strip():
                fence = ''
        elif m and not (m['fence'][0] == '`' and '`' in m['info']):
            flags.append(True)
            fence = m['fence']
        else:
            flags.append(False)
    return flags


def heading_level(line: str) -> int:
    m = HEADING_RE.match(line)
    return len(m['hashes']) if m else 0


def task_id(line: str) -> str:
    '''The task id of a task heading, or an empty string (task-brief's grammar).'''
    m = TASK_HEADING_RE.match(line)
    if not m or not any(c.isdigit() for c in m['id']):
        return ''
    return m['id']


def words(text: str) -> int:
    return len(text.split())


def section_end(lines: list[str], flags: list[bool], start: int) -> int:
    '''The index after the section whose heading is at start: the next heading of
    the same or a shallower level, or the next task heading at any depth.'''
    level = heading_level(lines[start])
    for index in range(start + 1, len(lines)):
        if flags[index]:
            continue
        line_level = heading_level(lines[index])
        if line_level and (line_level <= level or task_id(lines[index])):
            return index
    return len(lines)


def level_two_headings(lines: list[str], flags: list[bool]) -> list[int]:
    return [i for i, line in enumerate(lines) if not flags[i] and heading_level(line) == 2]


def outline_section(text: str) -> str | None:
    '''The body of the plan's ## Outline section, without its heading, or None.'''
    lines = text.split('\n')
    flags = fenced(lines)
    for index in level_two_headings(lines, flags):
        if HEADING_RE.match(lines[index])['title'] == 'Outline':
            return '\n'.join(lines[index + 1:section_end(lines, flags, index)])
    return None


def task_ids(group: str) -> list[str]:
    ids = []
    for item in re.split(r',|\band\b', group):
        item = item.strip()
        if not item:
            continue
        if m := RANGE_RE.match(item):
            ids += [str(n) for n in range(int(m['start']), int(m['end']) + 1)]
        else:
            ids.append(item)
    return ids


def slices(outline: str) -> list[Slice]:
    '''The slices of an Outline body, in order.'''
    found: list[dict] = []
    current = None
    lines = outline.split('\n')
    for line, in_fence in zip(lines, fenced(lines)):
        if in_fence:
            continue
        if m := SLICE_RE.match(line):
            current = {'number': int(m['number']), 'change': [m['change']], 'field': 'change',
                       'has_check': False, 'has_needs': False}
            found.append(current)
        elif not line.strip():
            continue
        elif current is None:
            continue
        elif not line[0].isspace():
            current = None
        elif CHECK_RE.match(line):
            current['has_check'], current['field'] = True, 'check'
        elif NEEDS_RE.match(line):
            current['has_needs'], current['field'] = True, 'needs'
        elif current['field'] == 'change':
            current['change'].append(line.strip())
    result = []
    for s in found:
        change = ' '.join(part.strip() for part in s['change'])
        tasks: list[str] = []
        if m := TASK_GROUP_RE.search(change):
            tasks = task_ids(m['ids'])
            change = change[:m.start()].strip()
        result.append(Slice(s['number'], change, tasks, s['has_check'], s['has_needs']))
    return result


def task_sections(text: str) -> dict[str, str]:
    '''Each task's section, heading included, by task id, in plan order.'''
    lines = text.split('\n')
    flags = fenced(lines)
    sections: dict[str, str] = {}
    for index, line in enumerate(lines):
        if flags[index]:
            continue
        tid = task_id(line)
        if tid and tid not in sections:
            sections[tid] = '\n'.join(lines[index:section_end(lines, flags, index)])
    return sections


def patch_paths(patch: Path) -> set[str]:
    '''The repo paths a git-format patch touches, read from its file headers only.'''
    paths: set[str] = set()
    in_header = False
    for line in patch.read_text(encoding='utf-8', errors='replace').split('\n'):
        if m := DIFF_GIT_RE.match(line):
            in_header = True
            paths.update((m['a'], m['b']))
        elif line.startswith('@@'):
            in_header = False
        elif in_header:
            for prefix in ('--- a/', '+++ b/', 'rename from ', 'rename to ', 'copy from ', 'copy to '):
                if line.startswith(prefix):
                    paths.add(line.removeprefix(prefix))
    return paths


def spans_outside_parens(text: str) -> list[str]:
    spans = []
    depth = 0
    for m in SPAN_OR_PAREN_RE.finditer(text):
        if m['span'] is not None:
            if depth == 0:
                spans.append(m['span'])
        elif m[0] == '(':
            depth += 1
        else:
            depth = max(depth - 1, 0)
    return spans


def task_files(section: str) -> set[str]:
    '''The paths a task names on its - Create: and - Modify: lines, outside fences
    and parentheses. Backticked spans when the line has any, else bare words.'''
    lines = section.split('\n')
    paths = set()
    for line, in_fence in zip(lines, fenced(lines)):
        if in_fence or not (m := FILES_LINE_RE.match(line)):
            continue
        spans = spans_outside_parens(m['rest'])
        if not spans:
            bare = PAREN_RE.sub(' ', m['rest'])
            spans = [w for w in re.findall(r'[^\s,;]+', bare) if not w.endswith(':') and ('.' in w or '/' in w)]
        paths.update(LINE_SUFFIX_RE.sub('', s.strip()).removeprefix('./') for s in spans)
    return paths


def names_file(section: str, name: str) -> bool:
    return re.search(rf'(?<![\w.-]){re.escape(name)}(?![\w-])', section) is not None


def copy_block(section: str) -> bool:
    lines = section.split('\n')
    for line in lines:
        m = FENCE_RE.match(line)
        if m and m['info'].strip().startswith('diff'):
            return True
    return any(OLD_COPY_RE.match(ln) for ln in lines) and any(NEW_COPY_RE.match(ln) for ln in lines)


def check_outline(text: str, tasks: dict[str, str]) -> list[str]:
    lines = text.split('\n')
    flags = fenced(lines)
    outline = outline_section(text)
    if outline is None:
        return ['fail: the plan has no ## Outline section']
    out = []
    firsts = level_two_headings(lines, flags)
    first = HEADING_RE.match(lines[firsts[0]])['title']
    if first != 'Outline':
        out.append(f'fail: ## Outline is not the first ## section (the first is ## {first})')
    count = words(outline)
    out.append(f'info: outline {count} words')
    if count > OUTLINE_WORD_CAP:
        out.append(f'fail: the Outline has {count} words, over the cap of {OUTLINE_WORD_CAP}')
    outline_lines = outline.split('\n')
    for line, in_fence in zip(outline_lines, fenced(outline_lines)):
        if not in_fence and (m := DECISION_RE.match(line)):
            out.append(f'fail: the Outline holds a decision bullet ({m["id"]}); decisions go under ## Decisions')
    covered = set()
    for s in slices(outline):
        if not s.change:
            out.append(f'fail: slice {s.number} has no change line')
        if not s.tasks:
            out.append(f'fail: slice {s.number} names no tasks; end its change line with (Task N) or (Tasks N-M)')
        if not s.has_check:
            out.append(f'fail: slice {s.number} has no Check: line')
        if not s.has_needs:
            out.append(f'warn: slice {s.number} has no Needs you: line')
        out += [f'fail: slice {s.number} names task {tid}, which the plan does not have'
                for tid in s.tasks if tid not in tasks]
        covered.update(s.tasks)
    out += [f'fail: task {tid} is in no slice' for tid in tasks if tid not in covered]
    return out


def check_patches(path: Path, tasks: dict[str, str]) -> list[str]:
    m = PLAN_RE.match(path.name)
    if not m:
        return []
    out = []
    order = list(tasks)
    applier: dict[str, str] = {}
    patches = sorted(path.parent.glob(f'{m["id"]}-*.patch'))
    for patch in patches:
        owner = next((tid for tid in order if names_file(tasks[tid], patch.name)), None)
        if owner is None:
            out.append(f'fail: patch {patch.name}: no task names it, so no task applies it')
        else:
            applier[patch.name] = owner
    appliers = set(applier.values())
    for patch in patches:
        owner = applier.get(patch.name)
        if owner is None:
            continue
        touched = patch_paths(patch)
        for tid in order[:order.index(owner)]:
            if tid in appliers:
                continue
            for hit in sorted(task_files(tasks[tid]) & touched):
                out.append(f'fail: patch {patch.name}: task {tid} modifies {hit} before task {owner} applies it')
    return out


def check_plan(path: Path) -> list[str]:
    '''The fail:, warn: and info: lines for one plan.'''
    text = path.read_text(encoding='utf-8', errors='replace')
    tasks = task_sections(text)
    out = check_outline(text, tasks)
    for tid, section in tasks.items():
        count = words(section)
        out.append(f'info: task {tid} {count} words')
        if count > TASK_WORD_WARN:
            out.append(f'warn: task {tid} has {count} words, over {TASK_WORD_WARN}: read it for transcript')
        if copy_block(section):
            out.append(f'warn: task {tid} holds an old/new copy block: move the wording to a copy patch')
    out += check_patches(path, tasks)
    return out


def lint(root: Path, above: int) -> list[str]:
    plans = root / 'specs' / 'plans'
    out = []
    ids_with_plans = set()
    checked = 0
    for entry in sorted(plans.iterdir()):
        m = PLAN_RE.match(entry.name)
        if not entry.is_file() or not m:
            continue
        ids_with_plans.add(m['id'])
        if int(m['id']) <= above:
            continue
        checked += 1
        rel = entry.relative_to(root)
        for line in check_plan(entry):
            kind, _, msg = line.partition(': ')
            if kind != 'info':
                out.append(f'{kind}: {rel}: {msg}')
    for entry in sorted(plans.iterdir()):
        m = PATCH_RE.match(entry.name)
        if entry.is_file() and m and m['id'] not in ids_with_plans:
            out.append(f'fail: {entry.relative_to(root)}: no {m["id"]}-*.md beside it, so its plan has retired;'
                       f' git mv it to specs/plans/completed/ with the plan')
    out.append(f'info: checked {checked} plans above {above}')
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Check a plan\'s Outline, tasks and copy patches.')
    sub = parser.add_subparsers(dest='command', required=True)
    check = sub.add_parser('check', help='check one plan')
    check.add_argument('plan', type=Path)
    lint_parser = sub.add_parser('lint', help='check the live plans above an id')
    lint_parser.add_argument('--above', type=int, required=True)
    lint_parser.add_argument('--root', type=Path, default=Path('.'))
    args = parser.parse_args(argv)
    if args.command == 'check':
        if not args.plan.is_file():
            print(f'plan_check: no such plan file: {args.plan}', file=sys.stderr)
            return USAGE_ERROR
        lines = check_plan(args.plan)
    else:
        if not (args.root / 'specs' / 'plans').is_dir():
            print(f'plan_check: no specs/plans/ under {args.root}', file=sys.stderr)
            return USAGE_ERROR
        lines = lint(args.root, args.above)
    print('\n'.join(lines))
    return 1 if any(line.startswith('fail:') for line in lines) else 0


if __name__ == '__main__':
    sys.exit(main())
