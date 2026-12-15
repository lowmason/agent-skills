"""skills/writing-skills/scripts/evals/ blind sheets: one shuffled, labelled reply list for each case, and the key apart.

A sheet shows a reader the case, its rule and the replies of every arm and model in one shuffled list.
Each reply carries a seeded label and nothing else. The key (label to case, arm, model, run and rep) goes to
`<out>.key.json` beside the sheet folder. A reply's own text is kept as it is.
"""

import json
import random
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import suite

LABEL_BITS = 24
LABEL_DIGITS = LABEL_BITS // 4
RESULTS_FILE = 'results.json'
GRADES_FILE = 'grades.tsv'
GRADES_HEADER = '# reader: <name>; saw before: no\n'
KEY_SUFFIX = '.key.json'
SHEET_TEMPLATE = ('Case: {case}\n\n=== RULE ===\n{rule}\n\n=== CONVERSATION ===\n{conversation}\n\n'
                  '=== REPLIES ===\n\n')
REPLY_TEMPLATE = '--- {label} ---\n{reply}\n\n'


MIN_PREFIX = 7
REF_TOKEN = '[ref]'


class SheetError(Exception):
    pass


def _draw(rng: random.Random) -> int:
    return rng.getrandbits(LABEL_BITS)


def _inside_git(out: Path) -> bool:
    parent = out.parent
    while not parent.exists():
        parent = parent.parent
    try:
        done = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=parent, capture_output=True, text=True)
    except OSError:
        return False
    return done.returncode == 0


def _check_out(out: Path) -> Path:
    key_file = out.with_name(out.name + KEY_SUFFIX)
    if out.exists():
        raise SheetError(f'{out} exists')
    if key_file.exists():
        raise SheetError(f'{key_file} exists')
    if _inside_git(out):
        raise SheetError(f'{out} is inside a git repository')
    return key_file


def _hiding_pattern(root: Path, commits: list[str]) -> re.Pattern:
    """Match the run root path, each stamp commit (and its +digest form) and any prefix of 7 or more characters."""
    literals = {str(root), str(root.resolve())}
    for commit in commits:
        base, _, digest = commit.partition('+')
        literals.add(commit)
        for part in (base, digest):
            literals.update(part[:n] for n in range(MIN_PREFIX, len(part) + 1))
    return re.compile('|'.join(re.escape(x) for x in sorted(literals, key=len, reverse=True)), re.I)


def _wanted(value: str, allowed: list[str] | None) -> bool:
    return not allowed or value in allowed


def _gather(run_dirs: list[Path], cases, arms, models) -> dict[str, list[dict]]:
    """Every scored kept rep of the runs, grouped by case, with its place in the run and its reply text."""
    found: dict[str, list[dict]] = defaultdict(list)
    for root in run_dirs:
        root = Path(root)
        results = root / RESULTS_FILE
        if not results.is_file():
            raise SheetError(f'no {RESULTS_FILE} in {root}')
        data = json.loads(results.read_text())
        run_id = data['stamp']['run_id']
        hide = _hiding_pattern(root, list(data['stamp'].get('arms', {}).values()))
        for entry in data['reps']:
            case, arm, model, number = entry['case'], entry['arm'], entry['model'], entry['rep']
            if entry.get('void') or not (_wanted(case, cases) and _wanted(arm, arms) and _wanted(model, models)):
                continue
            path = root / case / arm / model / f'rep{number}.json'
            if not path.is_file():
                raise SheetError(f'{RESULTS_FILE} lists a rep with no kept file: {path.relative_to(root)}')
            kept = json.loads(path.read_text())
            if kept.get('void'):
                continue
            found[case].append({'case': case, 'arm': arm, 'model': model, 'run': run_id, 'rep': number,
                                'reply': hide.sub(REF_TOKEN, str(kept.get('result') or ''))})
    return found


def _label(rng: random.Random, taken: set[str]) -> str:
    while True:
        label = f'{_draw(rng):0{LABEL_DIGITS}x}'
        if label not in taken:
            taken.add(label)
            return label


def build(s: suite.Suite, run_dirs: list[Path], seed: int, out: Path, cases: list[str] | None = None,
          arms: list[str] | None = None, models: list[str] | None = None) -> dict:
    """Write one sheet per case under `out`, the grade file, and the key beside `out`. Return the key."""
    out = Path(out)
    key_file = _check_out(out)
    found = _gather(run_dirs, cases, arms, models)
    if not found:
        raise SheetError('no replies to put on a sheet')
    by_id = {case.id: case for case in s.cases}
    for case_id in found:
        if case_id not in by_id:
            raise SheetError(f'the suite has no case {case_id}')
    key: dict[str, dict] = {}
    taken: set[str] = set()
    out.mkdir(parents=True)
    for case_id in sorted(found):
        case = by_id[case_id]
        reps = sorted(found[case_id], key=lambda r: (r['run'], r['arm'], r['model'], r['rep']))
        rng = random.Random(seed)
        rng.shuffle(reps)
        text = SHEET_TEMPLATE.format(case=case_id, rule=case.rule.read_text(),
                                     conversation=case.conversation.read_text())
        for rep in reps:
            label = _label(rng, taken)
            key[label] = {k: rep[k] for k in ('case', 'arm', 'model', 'run', 'rep')}
            text += REPLY_TEMPLATE.format(label=label, reply=rep['reply'])
        (out / f'{case_id}.txt').write_text(text)
    (out / GRADES_FILE).write_text(GRADES_HEADER)
    key_file.write_text(json.dumps(key, indent=2) + '\n')
    return key
