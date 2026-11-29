'''Read plan 118's trigger reps: did the rep load its query's target, what did the listing hold, and the tally.

Copy of plan 111's triggers.py (specs/baseline/red-baseline-codes-description/kit/triggers.py). Its changes:
the skill under test is the target of each rep's query (queries.py), not one skill; outcome() applies the
owner's ruling of 2026-11-28 on a load before the first void event; and tally() gives load recall and the
near-miss false-load rate by skill, split and model, in place of plan 111's PASS rule (judge and verdict are
cut, since this suite takes a baseline and compares no arms).

Usage, from the repository root:
  uv run python <kit>/triggers.py loads <rep-dir>      prints `load` or `no-load` for the target, then each Skill call
  uv run python <kit>/triggers.py listing <rep-dir>    prints the skills in the stream's init record
  uv run python <kit>/triggers.py tally <runs-root>    prints each rep, the void reasons and the rates
<rep-dir> is a rep<N>/ folder under <query-id>/<arm>/<model>/ (run_trigger_reps.sh). The stream is read from
TE_TRIGGER_SCRATCH (audit.py's layout). <runs-root> holds <query-id>/new/<model>/rep<N>/ for the query ids of
queries.py, the arm new and the two models only. tally refuses any other name, so a probe or a pilot goes in a
root of its own.

A rep loads its target when its stream has any `tool_use` named `Skill` whose `skill` input is exactly the
target, whatever comes before it: a later call counts, and so does a rep that stopped on --max-turns or on its
budget. For a should-load query that is a load; for a near miss it is a false load. A load of the near miss's
sibling is not a false load. Each rep's loaded skills are kept in its row, so a later reading can ask about the
sibling; this plan scores no sibling load.

A rep is scored when audit.py finds no VOID reason in it, or when it loads its target before its first void event
(the owner's ruling of 2026-11-28): then it is scored as a load. A void rep that does not load its target before
that event is not scored. In each cell (query, model) the first scored rep, in rep-number order, counts; a later
rep is printed as `not counted`.
'''
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402
import queries  # noqa: E402
import rep_tools  # noqa: E402
import split  # noqa: E402

PARTS = ('train', 'validation', 'all')
CELLS = len(queries.QUERY_IDS) * len(cases.MODELS)


def target(prompt_id: str) -> str | None:
    '''The skill under test for a query id, or None for an id that is not a query (the probe).'''
    query = queries.QUERY_IDS.get(prompt_id)
    return query.target if query else None


def skill_calls(records: list[dict]) -> list[str]:
    '''The `skill` input of each Skill tool call, in stream order.'''
    return [name for name in (skill_of(call) for call in rep_tools.read_records(records)['calls']) if name is not None]


def skill_of(call: dict) -> str | None:
    '''The skill a call loads: its `skill` input when it is a Skill call ('' for a missing name), else None.'''
    if call.get('name') != 'Skill':
        return None
    name = (call.get('input') or {}).get('skill')
    return name if isinstance(name, str) else ''


def loaded_skills(calls: list[dict]) -> list[str]:
    '''Each skill the calls load, once, in the order of its first call.'''
    found = []
    for name in (skill_of(call) for call in calls):
        if name and name not in found:
            found.append(name)
    return found


def first_load_at(calls: list[dict], skill: str) -> int | None:
    '''The record of the first Skill call that loads skill, or None.'''
    found = [call.get('at') for call in calls if skill_of(call) == skill and call.get('at') is not None]
    return min(found, default=None)


def is_load_in(calls: list[dict], skill: str) -> bool:
    return any(skill_of(call) == skill for call in calls)


def is_load(records: list[dict], skill: str) -> bool:
    return skill in skill_calls(records)


def outcome(found: dict) -> dict:
    '''How the tally reads one audited rep (audit.audit_rep): scored, a load of the target, rescued by the ruling of
    2026-11-28 (void, with the load before its first void event), and the skills it loaded.'''
    calls = found['stream']['calls']
    skill = target(found['where']['prompt'])
    skills = loaded_skills(calls)
    if not found['void']:
        return {'scored': True, 'load': is_load_in(calls, skill), 'rescued': False, 'skills': skills}
    load_at = first_load_at(calls, skill)
    rescued = load_at is not None and load_at < found['first_void']
    return {'scored': rescued, 'load': rescued, 'rescued': rescued, 'skills': skills}


def listing(records: list[dict]) -> list[str]:
    '''The skills in the first init record, as names.'''
    for record in records:
        if record.get('type') == 'system' and record.get('subtype') == 'init':
            found = []
            for item in record.get('skills') if isinstance(record.get('skills'), list) else []:
                name = item.get('name') if isinstance(item, dict) else item
                if isinstance(name, str):
                    found.append(name)
            return found
    return []


def load_records(rep: Path) -> list[dict]:
    import audit
    path = audit.stream_path(rep)
    if not path.is_file():
        raise SystemExit(f'refusing: no stream at {path}')
    return rep_tools.read_stream(path.read_bytes())[0]


def folders(parent: Path, allowed, what: str) -> list[Path]:
    '''The folders in parent, each of whose names must be in allowed. A hidden name is skipped.'''
    found = []
    for path in sorted(p for p in parent.iterdir() if not p.name.startswith('.')):
        if path.name not in allowed or not path.is_dir():
            shown = 'a query id of queries.py' if allowed is queries.QUERY_IDS else ', '.join(allowed)
            raise SystemExit(f'refusing: {path} is not a {what} folder ({shown})')
        found.append(path)
    return found


def empty_rates() -> dict:
    return {(skill, model, part): {'loads': 0, 'load_reps': 0, 'false_loads': 0, 'near_miss_reps': 0}
            for skill in queries.SKILLS for model in cases.MODELS for part in PARTS}


def tally(runs_root: Path) -> dict:
    '''Each rep's row, a line for each void rep, and the rates by (skill, model, part), part being the query's split
    or `all`. A rate holds loads of load_reps (should-load) and false_loads of near_miss_reps (near miss).'''
    import audit
    assigned = split.assign()
    rows, voids, rates, scored_cells = [], [], empty_rates(), 0
    for query_dir in folders(runs_root, queries.QUERY_IDS, 'query'):
        query = queries.QUERY_IDS[query_dir.name]
        for arm_dir in folders(query_dir, cases.ARMS, 'arm'):
            for model_dir in folders(arm_dir, cases.MODELS, 'model'):
                counted = False
                reps = sorted((p for p in model_dir.glob('rep*') if p.is_dir() and p.name[3:].isdigit()),
                              key=lambda p: int(p.name[3:]))
                for rep in reps:
                    found = audit.audit_rep(rep)
                    read = outcome(found)
                    if found['void']:
                        voids.append(f'{query_dir.name} {model_dir.name} {rep.name}: {"; ".join(found["void"])}')
                    if counted:
                        status = 'not counted'
                    elif not read['scored']:
                        status = 'void'
                    else:
                        counted = True
                        status = 'load' if read['load'] else 'no-load'
                        for part in (assigned[query.text], 'all'):
                            rate = rates[(query.target, model_dir.name, part)]
                            if query.label == queries.LOAD:
                                rate['load_reps'] += 1
                                rate['loads'] += int(read['load'])
                            else:
                                rate['near_miss_reps'] += 1
                                rate['false_loads'] += int(read['load'])
                    rows.append({'query': query_dir.name, 'model': model_dir.name, 'rep': rep.name, 'status': status,
                                 'rescued': read['rescued'] and status == 'load', 'skills': read['skills']})
                scored_cells += int(counted)
    return {'rows': rows, 'voids': voids, 'rates': rates, 'scored_cells': scored_cells}


def show_tally(result: dict) -> None:
    for row in result['rows']:
        status = 'load (before the first void event)' if row['rescued'] else row['status']
        print(f'rep {row["query"]} {row["model"]} {row["rep"]}: {status}; skills: {", ".join(row["skills"]) or "none"}')
    for line in result['voids']:
        print(f'void: {line}')
    for (skill, model, part), rate in result['rates'].items():
        print(f'{skill} {model} {part}: load recall {rate["loads"]}/{rate["load_reps"]}, '
              f'near-miss false loads {rate["false_loads"]}/{rate["near_miss_reps"]}')
    print(f'scored cells: {result["scored_cells"]} of {CELLS}')


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[1] not in ('loads', 'listing', 'tally'):
        raise SystemExit(__doc__)
    command, arg = sys.argv[1], Path(sys.argv[2]).resolve()
    if command == 'tally':
        show_tally(tally(arg))
        return
    records = load_records(arg)
    if command == 'loads':
        skill = target(arg.parent.parent.parent.name)
        if skill is None:
            raise SystemExit(f'refusing: {arg} is not under a query id folder')
        print('load' if is_load(records, skill) else 'no-load')
        print(f'Skill calls: {", ".join(skill_calls(records)) or "none"}')
    else:
        for name in listing(records):
            print(name)


if __name__ == '__main__':
    main()
