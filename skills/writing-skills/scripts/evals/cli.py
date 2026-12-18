#!/usr/bin/env python3
"""skills/writing-skills/scripts/evals/ command line: probe, pilot, register, run, read, sheets, panel, tally, report and calibrate.

Usage: cli.py <command> <suite-dir> [options]. Exit 0 when the command did its work, 2 on a refusal
(one line on stderr).

It wires the modules beside it:
- suite.py loads and hashes the suite folder;
- arms.py turns each arm into skill text at a commit;
- prompts.py builds one prompt for a case and an arm;
- runner.py runs isolated `claude -p` reps (probe.txt is its isolation probe prompt);
- scrub.py gives each kept rep its VOID reasons and scrubs it;
- register.py appends and checks the registration records;
- ledger.py holds the spend ledger and the scratch root;
- graders/sheets.py writes the blind sheets and their key;
- graders/panel.py runs the blind panel on one case's sheet (graders/panel_header.txt is its voter header);
- report.py tallies hand grades into results.json and prints the score table;
- calibrate.py scores a panel's majorities against hand grades and writes calibration.json (no model call).

Raw output goes under the scratch root only. `run` writes kept reps and results.json under
<suite-dir>/../runs/round<r>/<run-id>/; the harness never commits.
"""

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import arms
import calibrate
import prompts
import register
import report
import runner
import scrub
import suite
from graders import panel, sheets
from ledger import Ledger, SpendCap, scratch_root

EXIT_OK = 0
EXIT_REFUSED = 2
PROBE_FILE = Path(__file__).resolve().parent / 'probe.txt'
RUNS_DIR = 'runs'
RESULTS_FILE = 'results.json'
REP_FILE = re.compile(r'^rep(\d+)\.json$')
RUN_ID = re.compile(r'^run(\d+)$')
ROUND_DIR = re.compile(r'^round\d+$')
SHEETS_DIR = 'sheets'
PANEL_DIR = 'panel'
ACTION = re.compile(r'^\s*ACTION:\s*(\S*)')
COST_KEY = 'total_cost_usd'
NO_AIDS = 'none'
NO_ACTIONS = '(no action)'
SEQUENCE_JOIN = ' > '
COST_DIGITS = 6  # 3 * 0.10 is 0.30000000000000004 in floats; round the worst case before the cap check


class CliError(Exception):
    pass


REFUSALS = (CliError, suite.SuiteError, arms.ArmError, prompts.PromptError, register.RegisterError,
            runner.RunnerError, SpendCap, scrub.PrivacyLeak, sheets.SheetError, panel.PanelError, report.ReportError,
            calibrate.CalibrationError)


def _repo_root(suite_dir: Path) -> Path:
    done = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=suite_dir, capture_output=True, text=True)
    if done.returncode != 0:
        raise CliError(f'{suite_dir} is not inside a git repository')
    return Path(done.stdout.strip())


def _pick(wanted: list[str] | None, names: tuple[str, ...], kind: str) -> list[str]:
    if not wanted:
        return list(names)
    for name in wanted:
        if name not in names:
            raise CliError(f'the suite has no {kind} {name}')
    return [name for name in names if name in wanted]


def _rep_numbers(directory: Path) -> list[int]:
    if not directory.is_dir():
        return []
    return [int(m.group(1)) for p in directory.iterdir() if (m := REP_FILE.match(p.name))]


def _next_numbers(dirs: list[Path], count: int) -> list[int]:
    start = max((n for d in dirs for n in _rep_numbers(d)), default=0) + 1
    return list(range(start, start + count))


def _raw_cost(raw_dir: Path, numbers: list[int]) -> float:
    total = 0.0
    for number in numbers:
        path = raw_dir / runner.RAW_NAME.format(number=number)
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text())
        except json.JSONDecodeError:
            continue
        cost = data.get(COST_KEY) if isinstance(data, dict) else None
        if isinstance(cost, (int, float)) and not isinstance(cost, bool):
            total += float(cost)
    return total


def _worst_case(reps: int, per_rep_usd: float) -> float:
    return round(reps * per_rep_usd, COST_DIGITS)


def _batch(book: Ledger, command: str, s: suite.Suite, prompt: str, model: str, numbers: list[int],
           raw_dir: Path) -> list[runner.Rep]:
    """Check the cap, run one batch, and count what its raw files cost, even when a rep raised."""
    book.check(_worst_case(len(numbers), s.per_rep_usd), command)
    try:
        return runner.run_batch(prompt, s.shape, model, s.per_rep_usd, numbers, raw_dir)
    finally:
        book.add(command, _raw_cost(raw_dir, numbers))


def _verdict(rep_void: list[str]) -> str:
    return f'VOID({", ".join(rep_void)})' if rep_void else 'scored'


def _cells(s: suite.Suite, args) -> list[tuple[suite.Case, suite.Arm, str]]:
    case_ids = _pick(args.case, tuple(c.id for c in s.cases), 'case')
    arm_names = _pick(args.arm, tuple(a.name for a in s.arms), 'arm')
    models = _pick(args.model, s.models, 'model')
    return [(case, arm, model) for case in s.cases if case.id in case_ids
            for arm in s.arms if arm.name in arm_names for model in models]


def cmd_probe(s: suite.Suite, args) -> int:
    book = Ledger(s.name, s.cap_usd)
    book.check(_worst_case(len(s.models), s.per_rep_usd), 'probe')
    prompt = PROBE_FILE.read_text()
    for model in s.models:
        raw_dir = scratch_root() / s.name / 'probe' / model
        reps = _batch(book, 'probe', s, prompt, model, _next_numbers([raw_dir], 1), raw_dir)
        for rep in reps:
            print(f'{model}: {rep.kept.get("result", "")}')
    return EXIT_OK


def cmd_pilot(s: suite.Suite, args) -> int:
    cells = _cells(s, args)
    book = Ledger(s.name, s.cap_usd)
    repo = _repo_root(s.dir)
    texts = {}
    for case, arm, model in cells:
        if arm.name not in texts:
            texts[arm.name] = arms.materialize(s, arm, repo)
        raw_dir = scratch_root() / s.name / 'pilot' / case.id / arm.name / model
        prompt = prompts.build(s, case, texts[arm.name])
        for rep in _batch(book, 'pilot', s, prompt, model, _next_numbers([raw_dir], args.reps), raw_dir):
            print(f'== {case.id}/{arm.name}/{model}/rep{rep.number} unscored: exit={rep.exit_status} '
                  f'cost=${rep.cost_usd:.4f} {_verdict(rep.void)}')
            print(rep.kept.get('result', ''))
    return EXIT_OK


def cmd_register(s: suite.Suite, args) -> int:
    record = register.append(s.dir, runner.claude_version(), args.note, date.today())
    print(f'round {record["round"]} registered; commit {s.dir}/{register.REGISTRATION_FILE}')
    return EXIT_OK


def _run_id(round_dir: Path, into: str | None) -> str:
    if into is not None:
        if not RUN_ID.match(into) or not (round_dir / into).is_dir():
            raise CliError(f'no run {into} in {round_dir}')
        return into
    taken = [int(m.group(1)) for p in round_dir.iterdir() if (m := RUN_ID.match(p.name))] \
        if round_dir.is_dir() else []
    return f'run{max(taken, default=0) + 1}'


def _tokens(kept: dict) -> dict:
    usage = kept.get('usage')
    usage = usage if isinstance(usage, dict) else {}
    return {'input': usage.get('input_tokens', 0), 'output': usage.get('output_tokens', 0)}


def _kept_reps(run_root: Path) -> list[tuple[tuple[str, str, str, int], dict]]:
    found = []
    for path in run_root.glob('*/*/*/rep*.json'):
        match = REP_FILE.match(path.name)
        if not match:
            continue
        case, arm, model = path.relative_to(run_root).parts[:3]
        found.append(((case, arm, model, int(match.group(1))), json.loads(path.read_text())))
    return sorted(found, key=lambda item: item[0])


GRADE_KEYS = ('verdict', 'blind', 'alt')


def _write_results(run_root: Path, stamp: dict) -> None:
    """Rebuild the reps from the kept files. A rep already in results.json keeps its grade, and so do the other sections."""
    path = run_root / RESULTS_FILE
    earlier = json.loads(path.read_text()) if path.exists() else {}
    stamp = earlier.get('stamp', stamp)
    graded = {(r['case'], r['arm'], r['model'], r['rep']): r for r in earlier.get('reps', [])}
    reps = []
    for place, kept in _kept_reps(run_root):
        case, arm, model, number = place
        rep = {'case': case, 'arm': arm, 'model': model, 'rep': number, 'void': kept.get('void', []),
               'cost_usd': kept.get(COST_KEY, 0), 'tokens': _tokens(kept), 'verdict': None}
        rep.update({key: graded[place][key] for key in GRADE_KEYS if key in graded.get(place, {})})
        reps.append(rep)
    sections = {key: value for key, value in earlier.items() if key not in ('stamp', 'reps')}
    path.write_text(json.dumps({'stamp': stamp, 'reps': reps, **sections}, indent=2) + '\n')


def cmd_run(s: suite.Suite, args) -> int:
    repo = _repo_root(s.dir)
    record = register.check(s.dir, repo)
    cells = _cells(s, args)
    reps_each = args.reps if args.reps is not None else s.reps
    book = Ledger(s.name, s.cap_usd)
    round_name = f'round{record["round"]}'
    round_dir = s.dir.parent / RUNS_DIR / round_name
    run_id = _run_id(round_dir, args.into)
    run_root = round_dir / run_id
    texts = {arm.name: arms.materialize(s, arm, repo) for arm in s.arms}
    stamp = {'suite': s.name, 'suite_hash': record['suite_hash'], 'round': record['round'], 'run_id': run_id,
             'date': date.today().isoformat(), 'cli_version': runner.claude_version(), 'models': list(s.models),
             'arms': {name: text.commit for name, text in texts.items()}}
    command = f'run {round_name}/{run_id}'
    for case, arm, model in cells:
        cell = f'{case.id}/{arm.name}/{model}'
        kept_dir = run_root / cell
        raw_dir = scratch_root() / s.name / round_name / run_id / cell
        numbers = _next_numbers([kept_dir, raw_dir], reps_each)
        prompt = prompts.build(s, case, texts[arm.name])
        try:
            reps = _batch(book, command, s, prompt, model, numbers, raw_dir)
        except Exception as err:
            # A rep that raised (a PrivacyLeak, say) gets no kept file; its batch-mates that finished do.
            finished = getattr(err, 'finished', [])
            if finished:
                _keep_reps(kept_dir, cell, finished)
                _write_results(run_root, stamp)
            raise
        _keep_reps(kept_dir, cell, reps)
        _write_results(run_root, stamp)
    return EXIT_OK


def _keep_reps(kept_dir: Path, cell: str, reps: list[runner.Rep]) -> None:
    for rep in reps:
        kept_dir.mkdir(parents=True, exist_ok=True)
        (kept_dir / f'rep{rep.number}.json').write_text(json.dumps(rep.kept, indent=2, ensure_ascii=False) + '\n')
        print(f'{cell}/rep{rep.number} exit={rep.exit_status} cost=${rep.cost_usd:.4f} {_verdict(rep.void)}')


def _actions(reply: str) -> list[str]:
    return [line for line in reply.splitlines() if ACTION.match(line)]


def cmd_read(s: suite.Suite, args) -> int:
    run_root = Path(args.run)
    if not run_root.is_dir():
        raise CliError(f'no run directory {run_root}')
    aids = {name: re.compile(regex, re.I | re.M) for name, regex in s.aids.items()}
    groups: dict[str, Counter] = defaultdict(Counter)
    total = 0.0
    for (case, arm, model, number), kept in _kept_reps(run_root):
        reply = str(kept.get('result') or '')
        cost = kept.get(COST_KEY, 0) or 0
        total += cost
        hits = [name for name, rx in aids.items() if rx.search(reply)]
        print(f'== {case}/{arm}/{model}/rep{number}: cost=${cost:.4f} {_verdict(kept.get("void", []))} '
              f'aids={",".join(hits) or NO_AIDS}')
        actions = _actions(reply)
        for line in actions:
            print(line)
        print(reply)
        print()
        words = [ACTION.match(line).group(1) for line in actions]
        groups[case][SEQUENCE_JOIN.join(words) or NO_ACTIONS] += 1
    print('groups')
    for case, counter in groups.items():
        for sequence, count in counter.most_common():
            print(f'group {case}: {sequence} x{count}')
    print(f'total cost ${total:.4f}')
    return EXIT_OK


def _round_of(run_dirs: list[Path]) -> str:
    """The round the given runs belong to: their stamp's round, else their round<r> parent. One round only."""
    rounds = set()
    for root in run_dirs:
        results = root / RESULTS_FILE
        stamped = json.loads(results.read_text()).get('stamp', {}).get('round') if results.is_file() else None
        if stamped is not None:
            rounds.add(f'round{stamped}')
        elif ROUND_DIR.match(root.parent.name):
            rounds.add(root.parent.name)
        else:
            raise CliError(f'cannot tell the round of {root}')
    if len(rounds) != 1:
        raise CliError(f'the runs span more than one round: {", ".join(sorted(rounds))}')
    return rounds.pop()


def cmd_sheets(s: suite.Suite, args) -> int:
    run_dirs = [Path(r).resolve() for r in args.run]
    for root in run_dirs:
        if not root.is_dir():
            raise CliError(f'no run directory {root}')
    cases = _pick(args.case, tuple(c.id for c in s.cases), 'case') if args.case else None
    arm_names = _pick(args.arm, tuple(a.name for a in s.arms), 'arm') if args.arm else None
    models = _pick(args.model, s.models, 'model') if args.model else None
    out = scratch_root() / s.name / SHEETS_DIR / f'{_round_of(run_dirs)}-s{args.seed}'
    sheets.build(s, run_dirs, args.seed, out, cases, arm_names, models)
    print(out)
    return EXIT_OK


def cmd_panel(s: suite.Suite, args) -> int:
    case = _pick([args.case], tuple(c.id for c in s.cases), 'case')[0]
    sheet_dir = Path(args.sheets).resolve()
    if not sheet_dir.is_dir():
        raise CliError(f'no sheet folder {sheet_dir}')
    base = scratch_root() / s.name / PANEL_DIR
    n = 1
    while any(p.exists() for p in (base / f'{sheet_dir.name}-{case}-s{args.seed}-{n}',
                                   base / f'{sheet_dir.name}-{case}-s{args.seed}-{n}{panel.RAW_SUFFIX}')):
        n += 1
    out = base / f'{sheet_dir.name}-{case}-s{args.seed}-{n}'
    panel.run_panel(s, sheet_dir, case, args.seed, out)
    print(out)
    return EXIT_OK


def cmd_tally(s: suite.Suite, args) -> int:
    sheet_dir = Path(args.sheets).resolve()
    if not sheet_dir.is_dir():
        raise CliError(f'no sheet folder {sheet_dir}')
    given = (args.alt_name, args.alt_rule, args.alt_grades)
    if any(given) and not all(given):
        raise CliError('--alt-name, --alt-rule and --alt-grades go together')
    alt = (args.alt_name, Path(args.alt_rule), Path(args.alt_grades)) if all(given) else None
    for run_id, counts in report.tally(s, sheet_dir, alt).items():
        for row in counts:
            print(f'{run_id} {row["case"]}/{row["arm"]}/{row["model"]}: {row["passes"]}/{row["n"]} {row["pattern"]}')
    return EXIT_OK


def cmd_report(s: suite.Suite, args) -> int:
    run_dirs = [Path(run).resolve() for run in args.run]
    if len(set(run_dirs)) != len(run_dirs):
        raise CliError('duplicate run directory')
    results = [report.load_results(root / RESULTS_FILE) for root in run_dirs]
    _round_of(run_dirs)
    print(report.report(results, s), end='')
    return EXIT_OK


def cmd_calibrate(s: suite.Suite, args) -> int:
    case = _pick([args.case], tuple(c.id for c in s.cases), 'case')[0]
    sheet_dir = Path(args.sheets).resolve()
    if not sheet_dir.is_dir():
        raise CliError(f'no sheet folder {sheet_dir}')
    panel_dir = Path(args.panel).resolve()
    if not panel_dir.is_dir():
        raise CliError(f'no panel folder {panel_dir}')
    record = calibrate.calibrate(s, case, sheet_dir, panel_dir, runner.claude_version())
    print(f'n={record["n"]} agreements={record["agreements"]} meets={record["meets"]}')
    return EXIT_OK


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='cli.py', description='Eval harness: probe, pilot, register, run, read, sheets, panel, tally, report, calibrate.')
    sub = parser.add_subparsers(dest='command', required=True)
    probe = sub.add_parser('probe', help='run the isolation probe once on each model')
    probe.set_defaults(func=cmd_probe)
    pilot = sub.add_parser('pilot', help='unscored reps, raw output in scratch only')
    pilot.add_argument('--case', action='append')
    pilot.add_argument('--arm', action='append')
    pilot.add_argument('--model', action='append')
    pilot.add_argument('--reps', type=int, required=True)
    pilot.set_defaults(func=cmd_pilot)
    reg = sub.add_parser('register', help='append a registration record')
    reg.add_argument('--note', default='')
    reg.set_defaults(func=cmd_register)
    run = sub.add_parser('run', help='scored reps under the newest registration round')
    run.add_argument('--case', action='append')
    run.add_argument('--arm', action='append')
    run.add_argument('--model', action='append')
    run.add_argument('--into')
    run.add_argument('--reps', type=int)
    run.set_defaults(func=cmd_run)
    read = sub.add_parser('read', help='print the kept reps of one run for hand reading')
    read.add_argument('--run', required=True)
    read.set_defaults(func=cmd_read)
    sheet = sub.add_parser('sheets', help='write blind sheets and a key from kept runs')
    sheet.add_argument('--run', action='append', required=True)
    sheet.add_argument('--seed', type=int, required=True)
    sheet.add_argument('--case', action='append')
    sheet.add_argument('--arm', action='append')
    sheet.add_argument('--model', action='append')
    sheet.set_defaults(func=cmd_sheets)
    vote = sub.add_parser('panel', help='run the blind panel on one case of a sheet folder')
    vote.add_argument('--sheets', type=Path, required=True)
    vote.add_argument('--case', required=True)
    vote.add_argument('--seed', type=int, required=True)
    vote.set_defaults(func=cmd_panel)
    count = sub.add_parser('tally', help='write the hand verdicts of a graded sheet folder into results.json')
    count.add_argument('--sheets', type=Path, required=True)
    count.add_argument('--alt-name')
    count.add_argument('--alt-rule')
    count.add_argument('--alt-grades')
    count.set_defaults(func=cmd_tally)
    table = sub.add_parser('report', help='print the score table of one or more runs')
    table.add_argument('--run', action='append', required=True)
    table.set_defaults(func=cmd_report)
    cal = sub.add_parser('calibrate', help='score one case of a panel run against hand grades; writes calibration.json')
    cal.add_argument('--sheets', type=Path, required=True)
    cal.add_argument('--case', required=True)
    cal.add_argument('--panel', type=Path, required=True)
    cal.set_defaults(func=cmd_calibrate)
    for command in (probe, pilot, reg, run, read, sheet, vote, count, table, cal):
        command.add_argument('suite_dir', type=Path)
    return parser


def main(argv: list[str]) -> int:
    args = _parser().parse_args(argv)
    try:
        if getattr(args, 'reps', None) is not None and args.reps < 1:
            raise CliError('--reps must be at least 1')
        s = suite.load(args.suite_dir.resolve())
        return args.func(s, args)
    except REFUSALS as err:
        message = ' '.join(str(err).split())
        print(f'refused: {message}', file=sys.stderr)
        return EXIT_REFUSED


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
