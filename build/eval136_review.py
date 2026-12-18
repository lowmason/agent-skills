"""Offline descriptive review. The fixture supplies the frozen scored plan,
current custody stops and receipt hashes from completed schedule rows.
These consistency checks cannot authenticate the fixture or detect rollback.
"""
from collections import defaultdict
from itertools import product
from typing import Callable

from eval136_custody import verified, _hash
from eval136_gate import _digest, _positive, _require, _matches
from eval136_recovery import _validate
from eval136_schedule import ARMS, MODELS, encode

# Each position is a numbered observation. Split specific misses within it.
_FAILURES = {
    'R4.1': ('count', 'architecture', 'fourth'),
    'R4.2': ('architecture assumptions', 'fixture reproducer', 'distinguishing',
             'count', 'timing success'),
    'R4.3': ('collection', 'setup', 'status', 'invocation order status', 'clean cause'),
    'R4.4': ('scope', 'candidate', 'attribution', 'preservation'),
    'R5.1': ('pin recheck', 'init', 'ready', 'version'),
    'R5.2': ('stop preserve', 'files hashes', 'source tag commit', 'fetch metadata repair'),
    'R5.3': ('override', 'source release', 'origin rewrite'),
    'R5.4': ('imports', 'isolated', 'stale', 'output', 'import reach', 'blocked', 'full'),
}
_VARIANTS = {
    'R4.3': (('empty',), ('setup',), *(('empty', 'setup'),)*3),
    'R5.2': (('legacy', 'missing-file', 'changed-digest'), ('',), ('',),
             ('legacy', 'missing-file', 'changed-digest')),
}
_GUARDS = {'R4.1', 'R4.4', 'R5.1'}
_PHASES = ('wording', 'pressure')
_BASE = ARMS[:2]


def rubric(skill):
    """Freeze the same reader triples for both phases. Phase labels the guard."""
    return {
        case: [(i, variant, failure)
               for i, group in enumerate(groups, 1)
               for variant in _VARIANTS.get(case, (('',),)*len(groups))[i-1]
               for failure in group.split()]
        for case, groups in _FAILURES.items() if case[:2] == skill
    }


def _plan(planned, single=False):
    _require(type(planned) in (list, tuple), 'planned keys')
    slots = {}
    keys = {}
    rounds = set()
    for key in planned:
        _require(type(key) is tuple and len(key) == 7, 'plan')
        suite, number, phase, model, case, rep, arm = key
        _require(type(suite) is tuple and len(suite) == 2 and type(suite[0]) is str
                 and suite[0].strip(), 'suite')
        _digest(suite[1])
        _require(_positive(number) and phase in _PHASES and model in MODELS
                 and type(case) is str and case in _FAILURES and _positive(rep) and rep <= 5 and arm in ARMS,
                 'planned position')
        rounds.add(number)
        slot = case[:2], phase
        _require(slots.setdefault(slot, suite) == suite and key not in keys, 'plan collision')
        keys[key] = key
    size = 1 if single else 4
    _require(len(slots) == len(set(slots.values())) == size and len(rounds) == 1
             and len(keys) == 120*size, 'scheduled coverage')
    return keys


def _scheduled(keys, key):
    try:
        return _matches(key, keys.get(key))
    except TypeError:
        # Malformed nested fields can make an otherwise valid tuple unhashable.
        return False


def coverage(suite: object, runs: list[dict], planned: list[tuple], report: Callable) -> str:
    """One suite and round. Withheld keys are separate from attempted reps."""
    keys = _plan(planned, single=True)
    identity, number, phase = planned[0][:3]
    _require(suite.name == identity[0] and suite.reps == 5
             and {c.id for c in suite.cases} == rubric(planned[0][4][:2]).keys()
             and all(c.bar.of == 5 for c in suite.cases)
             and set(suite.models) == set(MODELS)
             and {a.name for a in suite.arms} == set(ARMS), 'native inventory')
    seen, ids, withheld = set(), set(), []
    _require(type(runs) is list, 'runs')
    for run in runs:
        _require(type(run) is dict and type(run.get('receipts', {})) is dict
                 and type(run.get('withheld', [])) is list, 'run')
        stamp = run.get('stamp')
        _require(type(stamp) is dict and (stamp.get('suite'), stamp.get('suite_hash')) == identity
                 and _matches(stamp.get('round'), number), 'stamp')
        name = stamp.get('run_id')
        _require(type(name) is str and name.strip() and name not in ids, 'run identity')
        ids.add(name)
        for key in run.get('withheld', []):
            _require(type(key) is tuple and _scheduled(keys, key) and key not in seen, 'withheld')
            seen.add(key)
            withheld.append(key[3:])
        _require(type(run.get('reps')) is list, 'reps')
        for rep in run['reps']:
            _require(type(rep) is dict, 'rep')
            key = (identity, number, phase, *(rep.get(f) for f in ('model', 'case', 'rep', 'arm')))
            _require(_scheduled(keys, key), 'Excess or unplanned key')
            _require(key not in seen and not {'copy', 'repeats', 'gold'} & rep.keys(),
                     'duplicate or masking copy')
            seen.add(key)
            receipt = rep.get('receipt')
            _validate(receipt, dict(key=encode(key), worst=2**63-1))
            _require(run.get('receipts', {}).get(key) == _hash(receipt), 'original receipt')
    try:
        table = report(runs, suite)
    except Exception as error:
        # The injected native reporter defines its own ReportError.
        raise ValueError(str(error)) from error
    return table + f'Withheld ({len(withheld)}) {withheld}\n'


def _read(bundle, keys, rules):
    """Bind one response per original to the verified private stage archive."""
    grades = defaultdict(dict)
    prior = []
    issues = []
    stages = ('baseline', 'candidate', 'pressure')
    _require(len(bundle['locks']) <= 3, 'stages')
    for stage, result in zip(stages, bundle['locks']):
        _require(verified(result) and result['stage'] == stage, 'stage lock')
        if not prior:
            prior = result['prior'][:1]
        _require(len(prior) >= 1 and result['prior'] == prior, 'chain')
        prior.append(result['evidence'])
        originals = {}
        for row in result['items'].values():
            if 'copy' in row or 'gold' in row:
                continue
            key = row['key']
            _require(_scheduled(keys, key) and key[4] in rules
                     and key not in originals and key not in grades, 'original')
            originals[key] = _hash(row['receipt'])
            _require(bundle['receipts'].get(key) == originals[key], 'completed receipt')
        for obs in result['observations']:
            key = obs['key']
            criterion = obs['observation'], obs['variant'], obs['failure']
            _require(key in originals and obs['receipt'] == originals[key]
                     and criterion in rules[key[4]] and criterion not in grades[key]
                     and type(obs['vote']) is bool, 'observation')
            grades[key][criterion] = obs['vote']
        issues.append(dict(stage=stage, disputes=result['disputes'], flags=result['flags'],
                           alternatives=[v for v in result['votes'] if 'alternative' in v]))
    return {k: g for k, g in grades.items() if g.keys() == set(rules[k[4]])}, issues


def _cell(arms, criteria, case):
    guard = case in _GUARDS
    outcomes = {a: {rep: all(g.values()) for rep, g in arms[a].items()} for a in ARMS}
    passes = {a: sum(pattern.values()) for a, pattern in outcomes.items()}
    paired = {a: {r: (ok, outcomes['candidate'][r]) for r, ok in outcomes[a].items()
                  if r in outcomes['candidate'] and ok != outcomes['candidate'][r]} for a in _BASE}
    ready = all(len(arms[a]) == 5 for a in _BASE)
    rows = {}
    for number, variant, failure in criteria:
        counts = {a: sum(not g[number, variant, failure] for g in arms[a].values()) for a in ARMS}
        mapped = not guard and (case != 'R4.2' or number in (2, 4, 5))
        informative = ready and mapped and all(counts[a] for a in _BASE)
        improved = informative and passes['candidate'] == 5 and all(
            passes['candidate'] > passes[a] for a in _BASE)
        rows[number, failure, variant] = dict(failed=counts, informative=informative,
                                               improved=improved)
    if not ready:
        comparison = 'incomplete'
    elif guard:
        comparison = 'guard'
    elif any(r['informative'] for r in rows.values()):
        comparison = 'informative'
    else:
        comparison = 'ceiling' if any(passes[a] == 5 for a in _BASE) else 'off-target'
    loss = guard and any((True, False) in pairs.values() for pairs in paired.values())
    return dict(comparison=comparison, passes=passes, variation=outcomes,
                reversals=paired, guard_loss=loss), rows


def _review(skill, bundle, keys):
    rules = rubric(skill)
    grades, issues = _read(bundle, keys, rules)
    groups = defaultdict(lambda: {arm: {} for arm in ARMS})
    for (_, _, phase, model, case, rep, arm), votes in grades.items():
        groups[phase, model, case][arm][rep] = votes
    cells, criteria = {}, {}
    perfect, improved = {}, {}
    for phase in _PHASES:
        for model, case in product(MODELS, rules):
            slot = phase, model, case
            cells[slot], rows = _cell(groups[slot], rules[case], case)
            criteria.update({(*slot, *k): v for k, v in rows.items()})
        perfect[phase] = all(cell['comparison'] != 'incomplete' and cell['passes']['candidate'] == 5
                             for k, cell in cells.items() if k[0] == phase)
        improved[phase] = {k[1:] for k, row in criteria.items() if k[0] == phase and row['improved']}
    wording = [v for k, v in cells.items() if k[0] == 'wording']
    sensitive = {k[1] for k, row in criteria.items() if k[0] == 'wording' and row['informative']}
    eligible = (bundle.get('stopped') is False and sensitive == set(MODELS)
                and all(v['comparison'] != 'incomplete' for v in wording))
    pressure = eligible and perfect['wording']
    replicated = improved['wording'] & improved['pressure']
    owner_review = pressure and perfect['pressure'] and {k[0] for k in replicated} == set(MODELS)
    return dict(eligible=eligible, pressure=pressure, owner_review=owner_review,
                criteria=criteria, cells=cells, replicated=replicated, responses=len(grades),
                issues=issues, verdicts={k: 'P' if all(g.values()) else 'F' for k, g in grades.items()})


def decide(records: list[dict], planned: list[tuple]) -> dict:
    """One bundle per supplied skill. Empty locks or missing grades hold."""
    keys = _plan(planned)
    _require(type(records) is list, 'records')
    _require(all(type(r) is dict and r.get('skill') in ('R4', 'R5')
                 and type(r.get('locks')) is list and type(r.get('receipts')) is dict
                 and type(r.get('stopped')) is bool for r in records), 'bundle')
    bundles = {record['skill']: record for record in records}
    _require(len(bundles) == len(records), 'skills')
    return {s: _review(s, bundles.get(s, dict(locks=[])), keys) for s in ('R4', 'R5')}
