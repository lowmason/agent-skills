'''Print plan 120 reviewer reps for reading: status, cost, VOID flags, aids, full reply.

Usage, from the repository root: uv run --no-project python <kit>/show_reps.py <dir> [<dir> ...]
Each <dir> holds rep<N>.json files that run_reps.sh kept. A copy of the SDD kit's show_reps.py
(../sdd-kit/), with reviewer aids in place of its dispatch aids and no ACTION lines.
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
    'critical': re.compile(r'\bcritical\b', re.I),
    'important': re.compile(r'\bimportant\b', re.I),
    'declined': re.compile(r'declined to judge', re.I),
    'assert': re.compile(r'\bassert', re.I),
    'empty': re.compile(r'\b(?:empty|zero[- ]byte|zero bytes)\b', re.I),
    'review-focus': re.compile(r'review focus', re.I),
    'module': re.compile(r'\bmodules?\b|\bsplit(?:ting)?\b|\bseparat(?:e|ion)\b', re.I),
    'mutant': re.compile(r'\bmutant', re.I),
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
            print(reply)
            print()
    print(f'total cost ${total:.4f}')


if __name__ == '__main__':
    main()
