"""skills/writing-skills/scripts/evals/ tally and report: hand grades into results.json, then the Markdown score table.

`tally` maps each sheet label to its rep through the key, writes the verdict, `blind` and any alternate reading
into the run's results.json and adds the counts. `report` reads results.json files only and prints the table.
`wilson` and `fisher_one_sided` are ported from plan 106's panel.py (:60 and :47).
"""

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import suite
from graders import sheets

Z95 = 1.959963984540054
PASS, FAIL = 'PASS', 'FAIL'
P, F = 'P', 'F'
GRADE_LETTER = {PASS: P, FAIL: F}
NO_SAW = 'no'
HEADER = re.compile(r'^# reader: (?P<reader>.+?); saw before: (?P<saw>no|[\w.-]+(?:\s*,\s*[\w.-]+)*)\s*$')
SHEET_ROUND = re.compile(r'^(round\d+)-')
RUNS_DIR = 'runs'
RESULTS_FILE = 'results.json'
CENTS = 2
COLUMNS = ('| Case | Arm | Model | Score | Bar | Verdict | Wilson 95% | Cost | VOID |'
           ' Planned | Observed | Valid | Passed | Failed | Ungraded | Missing valid | Excess | Complete |')
RULER = '|---' * (COLUMNS.count('|') - 1) + '|'
FOOTNOTE = 'Bars are counts. The interval is context: on 5 reps it is wide.'
MET, MISSED, INCOMPLETE = 'met', 'missed', 'incomplete'
RECORDED_ONLY = 'recorded only'
DOES_NOT_BIND = 'does not bind (control missed)'


class ReportError(Exception):
    pass


def fisher_one_sided(a_pass: int, a_n: int, b_pass: int, b_n: int) -> float:
    """One-sided Fisher exact p that arm A's pass rate is above arm B's (upper hypergeometric tail)."""
    passes, total = a_pass + b_pass, a_n + b_n
    denom = math.comb(total, a_n)
    top = min(passes, a_n)
    return sum(math.comb(passes, k) * math.comb(total - passes, a_n - k) for k in range(a_pass, top + 1)) / denom


def wilson(passes: int, n: int) -> tuple[float, float]:
    """95% Wilson score interval for passes out of n."""
    p = passes / n
    z2 = Z95 * Z95
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z95 * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return (centre - half, centre + half)


def _load_json(path: Path, what: str):
    if not Path(path).is_file():
        raise ReportError(f'no {what} {path}')
    try:
        return json.loads(Path(path).read_text())
    except json.JSONDecodeError as err:
        raise ReportError(f'{what} {path} is not valid JSON: {err}') from err


def read_grades(path: Path) -> tuple[dict[str, str], dict]:
    """Read a grade file: a `# reader: <name>; saw before: no|<case ids>` first line, then `<label>\\tPASS|FAIL`."""
    if not Path(path).is_file():
        raise ReportError(f'no grade file {path}')
    lines = Path(path).read_text().splitlines()
    head = HEADER.match(lines[0]) if lines else None
    if not head:
        raise ReportError(f'{path} needs a first line "# reader: <name>; saw before: no|<case ids>"')
    saw = head['saw']
    saw_before = [] if saw == NO_SAW else [c.strip() for c in saw.split(',')]
    grades: dict[str, str] = {}
    for number, line in enumerate(lines[1:], start=2):
        if not line.strip() or line.startswith('#'):
            continue
        label, _, grade = line.partition('\t')
        label, grade = label.strip(), grade.strip()
        if grade not in GRADE_LETTER:
            raise ReportError(f'{path} line {number}: grade {grade!r} is not {PASS} or {FAIL}')
        if label in grades:
            raise ReportError(f'{path} line {number}: label {label} is graded twice')
        grades[label] = grade
    return grades, {'reader': head['reader'], 'saw_before': saw_before}


def _check_labels(grades: dict[str, str], key: dict, where: Path) -> None:
    ungraded = sorted(set(key) - set(grades))
    if ungraded:
        raise ReportError(f'{where} leaves {len(ungraded)} sheet labels ungraded, such as {ungraded[0]}')
    unknown = sorted(set(grades) - set(key))
    if unknown:
        raise ReportError(f'{where} grades a label the key does not hold: {unknown[0]}')


def _run_root(s: suite.Suite, sheet_dir: Path, run_id: str) -> Path:
    match = SHEET_ROUND.match(sheet_dir.name)
    if not match:
        raise ReportError(f'cannot tell the round of the sheet folder {sheet_dir.name}')
    return s.dir.parent / RUNS_DIR / match.group(1) / run_id


def _pattern(letters: list[str]) -> str:
    return ''.join(letters)


def _counts(reps: list[dict]) -> list[dict]:
    cells: dict[tuple, list[tuple[int, dict]]] = defaultdict(list)
    for rep in reps:
        cells[(rep['case'], rep['arm'], rep['model'])].append((rep['rep'], rep))
    rows = []
    for (case, arm, model), items in sorted(cells.items()):
        items.sort(key=lambda item: item[0])
        scored = [r for _, r in items if r.get('verdict') in (P, F)]
        row = {'case': case, 'arm': arm, 'model': model, 'passes': sum(r['verdict'] == P for r in scored),
               'n': len(scored), 'pattern': _pattern([r['verdict'] for r in scored])}
        alts = sorted({name for r in scored for name in r.get('alt', {})})
        if alts:
            row['alt'] = {}
            for name in alts:
                letters = [r['alt'][name] for r in scored if name in r.get('alt', {})]
                row['alt'][name] = {'passes': letters.count(P), 'n': len(letters), 'pattern': _pattern(letters)}
        rows.append(row)
    return rows


def tally(s: suite.Suite, sheet_dir: Path, alt: tuple[str, Path, Path] | None = None) -> dict:
    """Write the hand verdicts of a graded sheet folder into each run's results.json. Refuse before any write."""
    sheet_dir = Path(sheet_dir)
    key_file = sheet_dir.with_name(sheet_dir.name + sheets.KEY_SUFFIX)
    key = _load_json(key_file, 'key file')
    grades, meta = read_grades(sheet_dir / sheets.GRADES_FILE)
    _check_labels(grades, key, sheet_dir / sheets.GRADES_FILE)
    alt_grades, alt_name, alt_hash = {}, None, None
    if alt is not None:
        alt_name, rule_file, grades_file = alt
        alt_grades, _ = read_grades(grades_file)
        _check_labels(alt_grades, key, Path(grades_file))
        if not Path(rule_file).is_file():
            raise ReportError(f'no alternate rule file {rule_file}')
        alt_hash = hashlib.sha256(Path(rule_file).read_bytes()).hexdigest()
    loaded: dict[str, tuple[Path, dict]] = {}
    for run_id in sorted({entry['run'] for entry in key.values()}):
        path = _run_root(s, sheet_dir, run_id) / RESULTS_FILE
        loaded[run_id] = (path, _load_json(path, f'{RESULTS_FILE} for {run_id}'))
    for label, entry in key.items():
        results = loaded[entry['run']][1]
        place = (entry['case'], entry['arm'], entry['model'], entry['rep'])
        rep = next((r for r in results['reps'] if (r['case'], r['arm'], r['model'], r['rep']) == place), None)
        if rep is None:
            raise ReportError(f'label {label} names a rep that {entry["run"]} does not list')
        if rep.get('void'):
            raise ReportError(f'label {label} names a void rep')
        rep['verdict'] = GRADE_LETTER[grades[label]]
        rep['blind'] = entry['case'] not in meta['saw_before']
        if alt_name is not None:
            rep.setdefault('alt', {})[alt_name] = GRADE_LETTER[alt_grades[label]]
    summary = {}
    for run_id, (path, results) in loaded.items():
        results['counts'] = _counts(results['reps'])
        if alt_name is not None:
            results['alt_readings'] = {**results.get('alt_readings', {}),
                                       alt_name: {'rule_sha256': alt_hash, 'deciding': False}}
        results['grader'] = {'reader': meta['reader'], 'saw_before': meta['saw_before']}
        path.write_text(json.dumps(results, indent=2) + '\n')
        summary[run_id] = results['counts']
    return summary


def _checked_stamp(result: dict) -> dict:
    if not isinstance(result, dict):
        raise ReportError('invalid result: expected an object')
    stamp = result.get('stamp', {})
    if not isinstance(stamp, dict):
        raise ReportError('invalid stamp: expected an object')
    for key, label in (('suite', 'suite name'), ('suite_hash', 'suite hash'), ('run_id', 'run ID')):
        if stamp.get(key) is not None and not isinstance(stamp[key], str):
            raise ReportError(f'invalid {label}: expected text')
    if stamp.get('round') is not None and type(stamp['round']) is not int:
        raise ReportError('invalid round: expected an integer')
    return stamp


def load_results(path: Path) -> dict:
    result = _load_json(path, RESULTS_FILE)
    _checked_stamp(result)  # The CLI reads the round before it calls report().
    return result


def _rep_cell(rep: dict) -> tuple[str, str, str]:
    if not isinstance(rep, dict):
        raise ReportError('invalid rep record: expected an object')
    for field in ('case', 'arm', 'model'):
        if not isinstance(rep.get(field), str):
            raise ReportError(f'invalid repetition field {field}: expected text')
    if type(rep.get('rep')) is not int or rep['rep'] < 1:
        raise ReportError('invalid repetition field rep: expected a positive integer')
    return rep['case'], rep['arm'], rep['model']


def _validate_inputs(results: list[dict], s: suite.Suite) -> list[str]:
    """Check all available identities before pooling reps across the selected runs."""
    inventory = {(case.id, arm.name, model) for case in s.cases for arm in s.arms for model in s.models}
    if len(inventory) != len(s.cases) * len(s.arms) * len(s.models):
        raise ReportError('duplicate planned cell: case IDs, arm names and model names must be unique')
    expected_hash = suite.suite_hash(s.dir)
    rounds, run_ids = set(), set()
    incomplete = False
    for result in results:
        stamp = _checked_stamp(result)
        if stamp.get('suite') is not None and stamp['suite'] != s.name:
            raise ReportError('run suite name differs from the loaded suite')
        if stamp.get('suite_hash') is not None and stamp['suite_hash'] != expected_hash:
            raise ReportError('run suite hash differs from the loaded suite')
        if stamp.get('round') is not None:
            rounds.add(stamp['round'])
            if len(rounds) > 1:
                raise ReportError('the runs span more than one round')
        run_id = stamp.get('run_id')
        if run_id:
            if run_id in run_ids:
                raise ReportError(f'duplicate run ID {run_id!r}')
            run_ids.add(run_id)
        if not run_id or any(stamp.get(key) is None for key in ('suite', 'suite_hash', 'round')):
            incomplete = True
        if not isinstance(result.get('reps'), list):
            raise ReportError('invalid reps: expected a list')
        seen = set()
        for rep in result['reps']:
            cell = _rep_cell(rep)
            if cell not in inventory:
                raise ReportError(f'cell outside suite: {cell!r}')
            key = cell, rep['rep']
            if key in seen:
                raise ReportError(f'duplicate rep {key!r} in run {run_id!r}')
            seen.add(key)
    return ['Run identity incomplete. Some duplicate runs may be undetectable.', ''] if incomplete else []


def _cell_reps(results: list[dict]) -> dict[tuple, list[dict]]:
    cells: dict[tuple, list[dict]] = defaultdict(list)
    for result in results:
        for rep in result['reps']:
            cells[(rep['case'], rep['arm'], rep['model'])].append(rep)
    for reps in cells.values():
        reps.sort(key=lambda r: r['rep'])
    return cells


@dataclass(frozen=True)
class Counts:
    planned: int
    observed: int
    valid: int
    passed: int
    failed: int
    void: int
    ungraded: int
    missing: int
    excess: int
    complete: bool


def _counts_for_cell(reps: list[dict], planned: int) -> Counts:
    passed = failed = void = ungraded = 0
    for rep in reps:
        grade = rep.get('verdict')
        if rep.get('void'):
            void += 1
        elif grade == P:
            passed += 1
        elif grade == F:
            failed += 1
        elif grade is None:
            ungraded += 1
        else:
            raise ReportError(f'unknown verdict {grade!r}')
    valid = passed + failed
    return Counts(planned, len(reps), valid, passed, failed, void, ungraded,
                  missing=max(planned - valid, 0), excess=max(valid - planned, 0),
                  complete=valid == planned and ungraded == 0)


def _bar_text(case: suite.Case) -> str:
    bar = case.bar
    return f'{bar.passes} of {bar.of}' + (' non-regression' if bar.non_regression else '')


def _status(cell: Counts) -> str:
    if cell.valid == 0:
        return 'unavailable'
    if cell.excess:
        return 'excess'
    return 'complete' if cell.complete else INCOMPLETE


def _verdict(case: suite.Case, arm_is_control: bool, cell: Counts, control: Counts) -> str:
    if not cell.complete:
        return _status(cell)
    if case.bar.non_regression:
        if arm_is_control:
            return RECORDED_ONLY
        if not control.complete:
            return INCOMPLETE
        if control.passed < case.bar.passes:
            return DOES_NOT_BIND
    return MET if cell.passed >= case.bar.passes else MISSED


def _coverage(arm: str, model: str, cells: list[Counts]) -> list[str]:
    groups = Counter(_status(cell) for cell in cells)
    complete = groups['complete']
    perfect = sum(cell.complete and cell.failed == 0 for cell in cells)
    rate = f'{perfect}/{complete}' if complete else 'unavailable'
    breakdown = ', '.join(f'{key} {groups[key]}' for key in (INCOMPLETE, 'unavailable', 'excess'))
    return [f'All-pass rate, {arm} {model}: {rate}',
            f'Coverage, {arm} {model}: {complete}/{len(cells)} ({breakdown})']


def _comparison(case: suite.Case, model: str, arm: str, control: str, counts: dict[str, Counts], verdict: str) -> str:
    reasons = [f'{name} {_status(counts[name])}' for name in (arm, control) if not counts[name].complete]
    if verdict == DOES_NOT_BIND:
        reasons.append(f'{control} missed')
    if reasons:
        reason = ', '.join(reasons)
        return f'{case.id} {model} {arm} above {control}: comparison withheld ({reason})'
    a, b = counts[arm], counts[control]
    p = fisher_one_sided(a.passed, a.valid, b.passed, b.valid)
    return f'Fisher one-sided, {arm} above {control}, {case.id} {model}: p={p:.3f}'


def report(results: list[dict], s: suite.Suite) -> str:
    """The Markdown score table, then the two-arm tests, the all-pass rates, flags and the footnote."""
    disclosures = _validate_inputs(results, s)
    cells = _cell_reps(results)
    control = s.control.name
    rows, comparisons, flags = [], [], []
    groups: dict[tuple, list[Counts]] = defaultdict(list)
    for case in s.cases:
        for model in s.models:
            counts = {arm.name: _counts_for_cell(cells.get((case.id, arm.name, model), []), case.bar.of)
                      for arm in s.arms}
            for arm in s.arms:
                reps = cells.get((case.id, arm.name, model), [])
                cell = counts[arm.name]
                passes, n = cell.passed, cell.valid
                pattern = _pattern([r['verdict'] for r in reps if not r.get('void') and r.get('verdict') in (P, F)])
                is_control = arm.name == control
                verdict = _verdict(case, is_control, cell, counts[control])
                interval = '[{:.2f}, {:.2f}]'.format(*wilson(passes, n)) if n else '-'
                if n and not cell.complete:
                    interval += ' (observed only)'
                score = f'{passes}/{n} {pattern}' if n else '-'
                cost = sum(r.get('cost_usd') or 0 for r in reps)
                complete = 'yes' if cell.complete else 'no'
                rows.append(f'| {case.id} | {arm.name} | {model} | {score} | {_bar_text(case)} '
                            f'| {verdict} | {interval} | ${cost:.{CENTS}f} | {cell.void} |'
                            f' {cell.planned} | {cell.observed} | {n} | {passes} | {cell.failed} | {cell.ungraded} |'
                            f' {cell.missing} | {cell.excess} | {complete} |')
                groups[arm.name, model].append(cell)
                if not is_control:
                    comparisons.append(_comparison(case, model, arm.name, control, counts, verdict))
                if is_control and not case.bar.non_regression and cell.complete and cell.failed == 0:
                    flags.append(f'{case.id} {model}: control shows no failure: nothing to fix.')
    lines = [COLUMNS, RULER, *rows, '', 'Observed = 0 means no supplied observations.', '']
    lines += disclosures
    lines += comparisons + ([''] if comparisons else [])
    for (arm_name, model), group in sorted(groups.items()):
        lines += _coverage(arm_name, model, group) + ['']
    lines += flags + ([''] if flags else [])
    unblind = sorted({f'{c} {a} {m}' for (c, a, m), reps in cells.items() if any(r.get('blind') is False for r in reps)})
    if unblind:
        lines += [f'Not blind (the reader saw these cases before): {", ".join(unblind)}', '']
    lines.append(FOOTNOTE)
    return '\n'.join(lines) + '\n'
