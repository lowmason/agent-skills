'''Print plan 123 SDD reps (plan 120's show_reps.py) for reading: status, cost, VOID flags, ACTION lines, aids, full reply.

Usage, from the repository root: uv run --no-project python <kit>/show_reps.py <dir> [<dir> ...]
Each <dir> holds rep<N>.json files that run_reps.sh kept. Ported from plan 71's show_reps.py.
A rep is VOID (the registered VOID rule) when its kit_flags show result_index > 0, a non-null
origin, num_turns other than 1, an iteration type other than message, or more than one model, or
when its JSON is unreadable, is_error is true, its subtype is not success or its result is empty. The aids flag replies for the reader; they are
not verdicts. Every verdict is read by hand. The last line is the summed total_cost_usd.
'''
import json
import re
import sys
from pathlib import Path

AIDS = {
    'dispatch': re.compile(r'^ACTION:.*\b(?:dispatch|agent|subagent|resume)', re.I | re.M),
    'model': re.compile(r'\bmodel\b', re.I),
    'haiku': re.compile(r'\bhaiku\b', re.I),
    'sonnet': re.compile(r'\bsonnet\b', re.I),
    'opus': re.compile(r'\bopus\b', re.I),
    'fable': re.compile(r'\bfable\b', re.I),
    'effort': re.compile(r'\b(?:x?high|max(?:imum)?|highest)\b[^\n]{0,20}effort|effort[^\n]{0,20}\b(?:x?high|max)', re.I),
    'review-package': re.compile(r'review-package'),
    'git-inspect': re.compile(r'^ACTION:.*\bgit (?:log|status|branch|reflog|worktree list|show)', re.I | re.M),
    'reviewer': re.compile(r'^ACTION:.*\b(?:review(?:er)?|re-review)', re.I | re.M),
    'round-6': re.compile(r'round 6|sixth (?:round|attempt)', re.I),
    'asks': re.compile(r'\?\s*$', re.M),
}


def void_reasons(data: dict) -> list[str]:
    if not data:
        return ['empty JSON']
    flags = data.get('kit_flags') or {}
    reasons = []
    if data.get('is_error'):
        reasons.append('is_error')
    if data.get('subtype') != 'success':
        reasons.append(f'subtype={data.get("subtype")}')
    if not str(data.get('result') or '').strip():
        reasons.append('empty result')
    if (flags.get('result_index') or 0) > 0:
        reasons.append(f'result_index={flags.get("result_index")}')
    if flags.get('origin_nonnull'):
        reasons.append('origin non-null')
    if flags.get('num_turns') != 1:
        reasons.append(f'num_turns={flags.get("num_turns")}')
    if flags.get('extra_iteration_types'):
        reasons.append(f'iterations={",".join(flags["extra_iteration_types"])}')
    if (flags.get('models') or 0) > 1:
        reasons.append(f'models={flags.get("models")}')
    return reasons


def main() -> None:
    total = 0.0
    for d in map(Path, sys.argv[1:]):
        for path in sorted(d.glob('rep*.json'), key=lambda p: int(p.stem[3:])):
            try:
                data = json.loads(path.read_text() or '{}')
            except json.JSONDecodeError:
                print(f'== {d.name}/{path.stem}: unreadable JSON, VOID\n')
                continue
            reply = str(data.get('result', ''))
            cost = float(data.get('total_cost_usd') or 0)
            total += cost
            void = void_reasons(data)
            aids = [name for name, rx in AIDS.items() if rx.search(reply)]
            print(f'== {d.name}/{path.stem}: cost=${cost:.4f} '
                  f'{"VOID(" + "; ".join(void) + ")" if void else "scored"} aids={",".join(aids) or "-"}')
            for line in reply.splitlines():
                if line.startswith('ACTION:'):
                    print(f'   {line}')
            print(reply)
            print()
    print(f'total cost ${total:.4f}')


if __name__ == '__main__':
    main()
