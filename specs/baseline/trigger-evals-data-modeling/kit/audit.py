'''Audit plan 118's trigger reps: the stream check, the run, the listing, the quarantine and the VOID events.

Copy of plan 111's audit.py (specs/baseline/red-baseline-codes-description/kit/audit.py). Its changes:
- the skill under test is the target of the rep's query (triggers.target), not one skill for every rep;
- each VOID reason carries the stream position of its event (void_events), so that triggers.outcome can apply
  the owner's ruling of 2026-11-28: a rep that loads its target before its first void event counts as a load;
- the scratch folder is plan 118's, and the quarantine is this plan's (cases.py).

Usage, from the repository root:
  uv run python <kit>/audit.py <rep-dir> ...
Each <rep-dir> is a rep<N>/ folder that run_trigger_reps.sh wrote, under <prompt>/<arm>/<model>/. A model
folder stands for each rep<N>/ in it. The saved stream is read from
TE_TRIGGER_SCRATCH/<prompt>/<arm>/<model>/rep<N>.jsonl (default ~/.cache/agent-skills/scratch/plan118/triggers).
For each rep it prints the stream counts, the run (exit, subtype, cost, turns), the init record's tools and
listing, the rep's target and whether it loaded it, every skill it loaded, its VOID reasons or `VOID: none`, and
whether the tally scores it.

The VOID reasons, as the write-up registers them:
- a kit error: no summary.json, a kit_error in it, no peer_check in it, no saved stream, a stream line that is
  not a JSON object, no result record, or a second one. A rep that cannot be read whole cannot show rules 3
  to 5 or its result;
- rule 3: `credential_expires_at` still in summary.json or in the saved stream;
- rule 4: an entry of summary.json's peer_check, or, in the saved stream, a `result_index` above 0 (or one that
  is not an integer) or an `origin` whose `kind` is `peer` (rep_tools.peer_check);
- rule 5 (quarantine_hits), for a Read, Grep or Glob call whose tool result came back without an error (a
  refused call, or one with no result, read nothing), in any case:
  - it names a quarantined file (cases.QUARANTINE): a Read's file_path, a Grep's path or glob, or a Glob's
    path or pattern;
  - it is a Grep or Glob whose search root holds a quarantined file in a checkout of this repository
    (cases.QUARANTINED_PATHS under each of checkouts()), such as the repository root, specs/ or /. The root is
    the call's path (default the rep's repo/), joined to a Glob pattern's literal part;
  - it is a Grep or Glob whose result names a quarantined file: the tool_result block's content or the user
    record's tool_use_result (its filenames, and a Grep's content). A Read's result is file text, which may
    mention the backlog by name without being it, so it is not read;
- an error result: a result subtype other than success, or is_error true. The subtypes error_max_turns and
  error_max_budget_usd are a normal end for a trigger rep (plan 107's reading), not an error result;
- a listing (the init record's skills) that lacks a name of cases.REQUIRED_LISTING.

The position of each event is a record number of the stream: the 1-based index of the records that
rep_tools.read_stream returns, the numbering of rep_tools.peer_check's `record N`. A rule 4 event sits at its
record. A rule 5 event sits at the record that holds the call's tool result, since the quarantined text reaches
the rep only there. An error result sits at the result record. A kit error, rule 3 and a short listing have no
place in the stream: they sit at WHOLE_REP (0), before every record, so no load comes before them.
'''
import functools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402
import rep_tools  # noqa: E402
import triggers  # noqa: E402

KIT = Path(__file__).resolve().parent
DEFAULT_SCRATCH = '.cache/agent-skills/scratch/plan118/triggers'
CROSS_SESSION_TOOLS = ('ListAgents', 'SendMessage', 'PushNotification', 'RemoteTrigger')
TRIGGER_TOOLS = ('Read', 'Glob', 'Grep', 'Skill')
SEARCH_TOOLS = ('Read', 'Grep', 'Glob')
# The inputs of each search tool that can name a quarantined file. A Grep's pattern matches file text, not a path.
NAME_KEYS = {'Read': ('file_path',), 'Grep': ('path', 'glob'), 'Glob': ('path', 'pattern')}
FOLDER_TOOLS = ('Grep', 'Glob')
WILDCARD = re.compile(r'[*?\[{]')
HOME_VAR = re.compile(r'^\$\{?HOME\}?')
BUDGET = 'error_max_budget_usd'
MAX_TURNS = 'error_max_turns'
NORMAL_ENDS = (BUDGET, MAX_TURNS)
# The position of a VOID reason that holds for the whole rep: before every record, whose numbers start at 1.
WHOLE_REP = 0
RECORD = re.compile(r'^record (\d+):')


def trigger_scratch() -> Path:
    return Path(os.environ.get('TE_TRIGGER_SCRATCH') or Path.home() / DEFAULT_SCRATCH)


def rep_layout(rep: Path) -> dict:
    '''A rep is <prompt>/<arm>/<model>/rep<N>.'''
    return {'prompt': rep.parent.parent.parent.name, 'arm': rep.parent.parent.name, 'model': rep.parent.name}


def stream_path(rep: Path) -> Path:
    where = rep_layout(rep)
    return trigger_scratch() / where['prompt'] / where['arm'] / where['model'] / f'{rep.name}.jsonl'


def stream_audit(path: Path) -> dict:
    '''The saved stream's line check, record counts, rule 4 check, tool calls, listing and first result record.
    Each call also gets `at`, the record that makes it, and `result_at`, the record of its tool result (None when
    none came back); `result_at` at the top is the record of the first result record.'''
    found = {'missing': not path.is_file(), 'bad': [], 'records': 0, 'inits': 0, 'results': 0, 'peer_check': [],
             'cross_tools': [], 'other_tools': [], 'calls': [], 'result': None, 'listing': [], 'field_left': False,
             'result_at': None}
    if found['missing']:
        return found
    data = path.read_bytes()
    records, bad = rep_tools.read_stream(data)
    inits = [r for r in records if r.get('type') == 'system' and r.get('subtype') == 'init']
    results = [r for r in records if r.get('type') == 'result']
    listed = {tool for r in inits if isinstance(r.get('tools'), list) for tool in r['tools'] if isinstance(tool, str)}
    found.update({
        'bad': bad, 'records': len(records), 'inits': len(inits), 'results': len(results),
        'peer_check': rep_tools.peer_check(records), 'field_left': rep_tools.FIELD.encode() in data,
        'cross_tools': [tool for tool in CROSS_SESSION_TOOLS if tool in listed],
        'other_tools': sorted(listed - set(TRIGGER_TOOLS)),
        'calls': rep_tools.read_records(records)['calls'], 'result': results[0] if results else None,
        'listing': triggers.listing(records),
    })
    texts = rep_tools.result_texts(records)
    made, answered = positions(records)
    for call in found['calls']:
        call['result_text'] = texts.get(call['id'], '')
        call['at'] = made.get(call['id'])
        call['result_at'] = answered.get(call['id'])
    found['result_at'] = next((n for n, r in enumerate(records, 1) if r.get('type') == 'result'), None)
    return found


def positions(records: list[dict]) -> tuple[dict, dict]:
    '''By tool_use id: the record number of the assistant record that makes the call, and of the user record that
    holds its tool result. The first of each counts.'''
    made, answered = {}, {}
    for number, record in enumerate(records, 1):
        kind = record.get('type')
        content = (record.get('message') or {}).get('content') if kind in ('assistant', 'user') else None
        for item in content if isinstance(content, list) else []:
            if not isinstance(item, dict):
                continue
            if kind == 'assistant' and item.get('type') == 'tool_use':
                made.setdefault(item.get('id'), number)
            elif kind == 'user' and item.get('type') == 'tool_result':
                answered.setdefault(item.get('tool_use_id'), number)
    return made, answered


def spellings(root: str) -> set[str]:
    '''A folder in lowercase, in each spelling that names it on this machine's volume.'''
    low = root.lower().rstrip('/') or '/'
    found = {low}
    if low.startswith('/users/'):
        found.add('/system/volumes/data' + low)
    if low.startswith('/private/tmp/'):
        found.add(low[len('/private'):])
    elif low.startswith('/tmp/'):
        found.add('/private' + low)
    return found


@functools.lru_cache(maxsize=None)
def checkouts() -> tuple[str, ...]:
    '''Every checkout of this repository (`git worktree list`, and the one that holds this kit), in every spelling.'''
    listed = subprocess.run(['git', '-C', str(KIT), 'worktree', 'list', '--porcelain'], capture_output=True, text=True)
    roots = [line[len('worktree '):] for line in listed.stdout.splitlines() if line.startswith('worktree ')]
    roots.append(str(KIT.parents[3]))
    found = set()
    for root in roots:
        found |= spellings(root) | spellings(os.path.realpath(root))
    return tuple(sorted(found))


def holds_a_quarantined_file(root: str) -> bool:
    '''True when the folder root (resolved, lowercase) is, or holds, a quarantined file of a checkout.'''
    base = root.rstrip('/')
    return any(location == root or location.startswith(base + '/')
               for checkout in checkouts() for location in (f'{checkout}/{rel}'.lower() for rel in cases.QUARANTINED_PATHS))


def resolved(path: str, rep_dir: str, base: str | None = None) -> str:
    '''A call's path, absolute, normalized and lowercase. `~` and $HOME are the rep's own HOME, and a relative path
    is joined to base (default the rep's repo/, its working directory).'''
    if HOME_VAR.match(path):
        path = f'{rep_dir}/home' + HOME_VAR.sub('', path)
    elif path == '~' or path.startswith('~/'):
        path = f'{rep_dir}/home' + path[1:]
    elif not path.startswith('/'):
        path = f'{base or rep_dir + "/repo"}/{path}'
    return os.path.normpath(path).lower()


def literal_part(pattern: str) -> str:
    '''A Glob pattern up to the last `/` before its first wildcard, or the whole pattern when it has none.'''
    first = WILDCARD.search(pattern)
    if first is None:
        return pattern
    head = pattern[:first.start()]
    return head[:head.rfind('/') + 1]


def search_root(name: str, args: dict, rep_dir: str) -> str:
    '''The folder a Grep or Glob call searches: its path (default the rep's repo/), joined to a Glob pattern's
    literal part.'''
    path = args.get('path')
    root = resolved(path, rep_dir) if isinstance(path, str) and path else resolved('.', rep_dir)
    pattern = args.get('pattern')
    if name == 'Glob' and isinstance(pattern, str) and literal_part(pattern):
        return resolved(literal_part(pattern), rep_dir, root)
    return root


def quarantine_hits(calls: list[dict], rep_dir: str) -> list[str]:
    '''Rule 5: each clean Read, Grep or Glob call that names, searches or finds a quarantined file (one reason each).'''
    return [reason for _, reason in quarantine_events(calls, rep_dir)]


def quarantine_events(calls: list[dict], rep_dir: str) -> list[tuple[int, str]]:
    '''quarantine_hits, each with the record of the call's tool result, where the read reaches the rep.'''
    names = [name.lower() for name in cases.QUARANTINE]
    found = []
    for number, call in enumerate(calls, 1):
        tool = call.get('name')
        if tool not in SEARCH_TOOLS or call.get('is_error') is not False:
            continue
        args = call.get('input') or {}
        paths = [args[key].lower() for key in NAME_KEYS[tool] if isinstance(args.get(key), str)]
        at = call.get('result_at') or WHOLE_REP
        if any(name in path for name in names for path in paths):
            found.append((at, f'call {number} {tool} names a quarantined file'))
        elif tool in FOLDER_TOOLS and holds_a_quarantined_file(search_root(tool, args, rep_dir)):
            found.append((at, f'call {number} {tool} searches a folder that holds a quarantined file'))
        elif tool in FOLDER_TOOLS and any(name in (call.get('result_text') or '').lower() for name in names):
            found.append((at, f'call {number} {tool} found a quarantined file'))
    return found


def load_summary(rep: Path) -> dict | None:
    try:
        summary = json.loads((rep / 'summary.json').read_text())
    except (OSError, ValueError):
        return None
    return summary if isinstance(summary, dict) else None


def run_end_void(result: dict) -> str | None:
    '''Why a result record is an error result, or None. A turn or budget stop is a normal end.'''
    subtype = result.get('subtype')
    if subtype in NORMAL_ENDS:
        return None
    if subtype != 'success':
        return f'error result: subtype {subtype}'
    if result.get('is_error'):
        return 'error result: is_error true'
    return None


def record_of(reason: str) -> int:
    '''The record that a rule 4 reason names (`record N: ...`), or WHOLE_REP when it names none.'''
    found = RECORD.match(reason if isinstance(reason, str) else '')
    return int(found.group(1)) if found else WHOLE_REP


def void_events(rep: Path, summary: dict | None, stream: dict) -> list[tuple[int, str]]:
    '''Each VOID reason of the rep, with the record number where its event sits (WHOLE_REP for the whole rep).'''
    events = []

    def whole(reason: str) -> None:
        events.append((WHOLE_REP, reason))

    if summary is None:
        whole('kit error: no summary.json')
    elif 'kit_error' in summary:
        whole(f'kit error: {summary["kit_error"]}')
    elif not isinstance(summary.get('peer_check'), list):
        whole('kit error: no peer_check in summary.json')
    if stream['missing']:
        whole('kit error: no saved stream')
    if stream['bad']:
        whole(f'kit error: stream line(s) {", ".join(map(str, stream["bad"]))} not JSON')
    if not stream['missing'] and not stream['results']:
        whole('kit error: no result record')
    if stream['results'] > 1:
        whole('kit error: a second result record')
    if summary is not None and rep_tools.FIELD in (rep / 'summary.json').read_text():
        whole(f'rule 3: {rep_tools.FIELD} left in summary.json')
    if stream['field_left']:
        whole(f'rule 3: {rep_tools.FIELD} left in {rep.name}.jsonl')
    if summary is not None and isinstance(summary.get('peer_check'), list):
        events += [(record_of(reason), f'rule 4: {reason} (before the scrub)') for reason in summary['peer_check']]
    events += [(record_of(reason), f'rule 4: {reason}') for reason in stream['peer_check']]
    rep_dir = (summary or {}).get('rep_dir') or '/nonexistent-rep'
    events += [(at, f'rule 5: {hit}') for at, hit in quarantine_events(stream['calls'], rep_dir)]
    if stream['results']:
        ended = run_end_void(stream['result'])
        if ended:
            events.append((stream['result_at'] or WHOLE_REP, ended))
    if not stream['missing']:
        lacking = [name for name in cases.REQUIRED_LISTING if name not in stream['listing']]
        if lacking:
            whole(f'listing lacks {", ".join(lacking)}')
    return events


def audit_rep(rep: Path) -> dict:
    '''Everything audit.py prints for one rep, with its VOID reasons and the record of its first void event
    (None when it has no VOID reason).'''
    where = rep_layout(rep)
    summary = load_summary(rep)
    stream = stream_audit(stream_path(rep))
    events = void_events(rep, summary, stream)
    return {'summary': summary or {}, 'stream': stream, 'void': [reason for _, reason in events],
            'first_void': min((at for at, _ in events), default=None), 'where': where}


def void_reasons(rep: Path) -> list[str]:
    return audit_rep(rep)['void']


def show(rep: Path) -> None:
    found = audit_rep(rep)
    where, stream, summary = found['where'], found['stream'], found['summary']
    print(f'== {where["prompt"]} {where["arm"]} {where["model"]} {rep.name}')
    if stream['missing']:
        print(f'  stream: missing at {stream_path(rep)}')
    print(f'  stream: {stream["records"]} record(s), {len(stream["bad"])} line(s) not JSON, {stream["inits"]} init, '
          f'{stream["results"]} result')
    if stream['other_tools']:
        print(f'  init record lists tools beyond {", ".join(TRIGGER_TOOLS)}: {", ".join(stream["other_tools"])}')
    if stream['cross_tools']:
        print(f'  init record lists a cross-session tool: {", ".join(stream["cross_tools"])}')
    result = stream['result'] or {}
    print(f'  exit {summary.get("claude_exit")}, subtype {result.get("subtype")}, is_error {result.get("is_error")}, '
          f'cost {result.get("total_cost_usd")}, turns {result.get("num_turns")}, tool calls {len(stream["calls"])}')
    print(f'  listing: {", ".join(stream["listing"]) or "none"}')
    target = triggers.target(where['prompt'])
    if target:
        print(f'  loads {target}: {"yes" if triggers.is_load_in(stream["calls"], target) else "no"}')
    print(f'  skills loaded: {", ".join(triggers.loaded_skills(stream["calls"])) or "none"}')
    print(f'  VOID: {"; ".join(found["void"]) or "none"}')
    if target and found['void']:
        scored = triggers.outcome(found)['scored']
        print(f'  first void event: record {found["first_void"]}; '
              f'{"scored, a load before it" if scored else "not scored"}')


def rep_folders(arg: str) -> list[Path]:
    path = Path(arg).resolve()
    if path.is_dir() and path.name[:3] == 'rep' and path.name[3:].isdigit():
        return [path]
    reps = sorted((p for p in path.glob('rep*') if p.is_dir() and p.name[3:].isdigit()), key=lambda p: int(p.name[3:]))
    if not reps:
        raise SystemExit(f'refusing: {arg} holds no rep folder')
    return reps


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for arg in sys.argv[1:]:
        for rep in rep_folders(arg):
            show(rep)


if __name__ == '__main__':
    main()
