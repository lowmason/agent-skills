'''Backticked spans per 1,000 words for plan 127's plan reps. A reading aid: verdicts stay by hand.

Usage, from the repository root:
  uv run python <kit>/density.py <rep.json | plan.md> [...]
A rep JSON is read from its `result`. The text is cut at its first line that starts with `Patch`
(the scoring procedure); the part before the cut is the plan. The review text is the plan's
`## Outline` section plus its open-items section (`## Open for plan review`) when it has them, and
the whole plan when it has neither.

Counting rule (Task 3): a span is a match of `[^`\n]+` between two backticks; a word is a
whitespace-separated token. Both count over the whole review text, fenced blocks included. This
rule gives a median of 72 over plans 74 to 126 and 46.6 for plan 126, the figures the spec cites.
'''
import json
import re
import sys
from pathlib import Path

SPAN = re.compile(r'`[^`\n]+`')
REVIEW_HEADINGS = ('## Outline', '## Open for plan review')


def plan_part(text: str) -> str:
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith('Patch'):
            return '\n'.join(lines[:i])
    return text


def sections(text: str, headings: tuple[str, ...]) -> str:
    out, keep, fence = [], False, False
    for line in text.splitlines():
        if line.lstrip().startswith('```'):
            fence = not fence
        if not fence and (line.startswith('## ') or line.startswith('### ')):
            keep = line.strip() in headings
            continue
        if keep:
            out.append(line)
    return '\n'.join(out)


def review_text(text: str) -> tuple[str, str]:
    plan = plan_part(text)
    review = sections(plan, REVIEW_HEADINGS)
    return (review, 'review sections') if review.strip() else (plan, 'whole plan')


def density(text: str) -> tuple[int, int, float]:
    spans = len(SPAN.findall(text))
    words = len(text.split())
    return spans, words, 1000 * spans / words if words else 0.0


def main() -> None:
    for arg in sys.argv[1:]:
        path = Path(arg)
        raw = path.read_text()
        text = str(json.loads(raw).get('result', '')) if path.suffix == '.json' else raw
        review, scope = review_text(text)
        spans, words, per = density(review)
        print(f'{arg}: {scope} spans={spans} words={words} per1000={per:.1f}')


if __name__ == '__main__':
    main()
