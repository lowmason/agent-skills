'''Fail on a long skills/*/references/ file that has no matching table of contents.

Usage, from the repository root: python build/check_reference_tocs.py [--write]
Scans every *.md file under skills/*/references/, nested directories included. A file
longer than TOC_LINE_THRESHOLD lines with MIN_HEADINGS or more `## ` headings outside
fenced code blocks needs a `## Contents` section as its first `## ` heading. Its
column-0 `- ` bullets must equal the other `## ` headings, in order, text for text;
blank lines and indented sub-bullets in the section are ignored. Without --write, prints
one line per file that fails and exits 1. With --write, writes or refreshes the block in
each such file, just before its first `## ` heading, prints `wrote <path>` and exits 0.
A block that already matches is never touched, so a second --write changes nothing.
Paths print relative to the repository root.
'''
import argparse
import sys
from collections.abc import Sequence
from itertools import zip_longest
from pathlib import Path

from fences import fenced_lines

REPO = Path(__file__).resolve().parent.parent
TOC_LINE_THRESHOLD = 100
MIN_HEADINGS = 2
CONTENTS = 'Contents'
WRITE_HINT = '(run build/check_reference_tocs.py --write)'


def _heading_lines(text: str) -> list[tuple[int, str]]:
    '''(0-based line index, heading text) of each `## ` heading outside fenced blocks.'''
    fenced = fenced_lines(text)
    found = []
    for index, line in enumerate(text.split('\n')):
        if line.startswith('## ') and index + 1 not in fenced and line[3:].strip():
            found.append((index, line[3:].strip()))
    return found


def headings(text: str) -> list[str]:
    '''The `## ` headings outside fenced blocks, in order, a `## Contents` included.'''
    return [heading for _, heading in _heading_lines(text)]


def _listed(text: str) -> list[str]:
    '''The headings a table of contents lists: every `## ` heading but Contents.'''
    return [heading for heading in headings(text) if heading != CONTENTS]


def toc_entries(text: str) -> list[str] | None:
    '''The column-0 `- ` bullets of a `## Contents` that is the first `## ` heading, else None.'''
    found = _heading_lines(text)
    if not found or found[0][1] != CONTENTS:
        return None
    start = found[0][0]
    end = found[1][0] if len(found) > 1 else len(text.split('\n'))
    lines = text.split('\n')[start + 1:end]
    return [line[2:].strip() for line in lines if line.startswith('- ')]


def needs_toc(text: str) -> bool:
    '''True when the file is long enough, and has enough `## ` headings, to need a Contents.'''
    return len(text.splitlines()) > TOC_LINE_THRESHOLD and len(_listed(text)) >= MIN_HEADINGS


def render_toc(text: str) -> str:
    '''The file with its `## Contents` block written, or refreshed when it has drifted.

    The block goes just before the first non-Contents `## ` heading, so an H1, a banner
    and an intro stay above it. A `## Contents` section that is not the first `## `
    heading is removed, so the file keeps one block. A file whose block already matches
    comes back unchanged.
    '''
    wanted = _listed(text)
    if not wanted or toc_entries(text) == wanted:
        return text
    lines = text.split('\n')
    found = _heading_lines(text)
    block = [f'## {CONTENTS}', *(f'- {heading}' for heading in wanted), '']
    if found[0][1] == CONTENTS:
        return '\n'.join(lines[:found[0][0]] + block + lines[found[1][0]:])
    late = [(start, found[k + 1][0] if k + 1 < len(found) else len(lines))
            for k, (start, heading) in enumerate(found) if heading == CONTENTS]
    for start, end in reversed(late):
        del lines[start:end]
    found = _heading_lines('\n'.join(lines))
    first = found[0][0]
    if first and lines[first - 1].strip():
        block = ['', *block]
    return '\n'.join(lines[:first] + block + lines[first:])


def _mismatch(entries: list[str], wanted: list[str]) -> str:
    '''Describe the first place where the Contents entries and the headings disagree.'''
    for number, (entry, heading) in enumerate(zip_longest(entries, wanted), start=1):
        if entry == heading:
            continue
        if entry is None:
            return f'entry {number} is missing, expected {heading!r}'
        if heading is None:
            return f'entry {number} is {entry!r}, which matches no ## heading'
        return f'entry {number} is {entry!r}, expected {heading!r}'
    raise ValueError('the entries equal the headings')


def _problem(text: str) -> str | None:
    '''What is wrong with a file's table of contents, or None when it needs none or has one.'''
    if not needs_toc(text):
        return None
    entries, wanted = toc_entries(text), _listed(text)
    if entries is None:
        return (f'{len(text.splitlines())} lines and {len(wanted)} ## headings; '
                f'add a ## Contents list {WRITE_HINT}')
    if entries != wanted:
        return f'## Contents {_mismatch(entries, wanted)} {WRITE_HINT}'
    return None


NOT_UTF8 = 'is not valid UTF-8 (UnicodeDecodeError)'


def _flagged(root: Path) -> list[tuple[Path, str]]:
    '''(path, problem) for each references/ file that fails, in path order. A file that is
    not valid UTF-8 fails with NOT_UTF8, so it is named and not a traceback.'''
    out = []
    for path in sorted((root / 'skills').glob('*/references/**/*.md')):
        try:
            problem = _problem(path.read_text(encoding='utf-8'))
        except UnicodeDecodeError:
            problem = NOT_UTF8
        if problem:
            out.append((path, problem))
    return out


def violations(root: Path) -> list[str]:
    '''One message per references/ file under root/skills whose table of contents is wrong.'''
    return [f'{path.relative_to(root).as_posix()}: {problem}' for path, problem in _flagged(root)]


def main(argv: Sequence[str] | None = None, root: Path = REPO) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--write', action='store_true',
                        help='write or refresh the ## Contents block in each failing file')
    args = parser.parse_args(argv)
    if args.write:
        status = 0
        for path, problem in _flagged(root):
            if problem == NOT_UTF8:
                print(f'{path.relative_to(root).as_posix()}: {problem}')
                status = 1
                continue
            path.write_text(render_toc(path.read_text(encoding='utf-8')), encoding='utf-8')
            print(f'wrote {path.relative_to(root).as_posix()}')
        return status
    problems = violations(root)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
