"""Closed synthetic recorder. Only the trusted fixture supplies inputs.

A new invocation omits renewed. A restart supplies a bool and keeps the
private archive alongside the disposable database. Access counters and events
are per invocation. Completed outcomes, reservations and reviews are cumulative.
The only injected functions are the synthetic arm source and native pure
builder and reporter. No request has a configurable destination.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from eval136_custody import lock, _hash
from eval136_gate import _matches, _require
from eval136_prompt import render
from eval136_recovery import _check, advance, recover
from eval136_review import coverage, decide
from eval136_schedule import (_freeze, encode, initialize, reconcile, reserve,
                              transaction, withhold)


GATES = ('owner authorization and protected baseline reconciliation',
         'registration, frozen live materials and exact versions',
         'isolated probe, transfer permissions, spend and live execution',
         'independent readers, calibration, custody and live grading',
         'independent review, rollback, provenance and licensing',
         'conformance, size, references, dependencies, suites and lints',
         'owner release approval and deployment')


def _target(key):
    return key if len(key) == 7 else key[2]


def _stage(key):
    if key[2] == 'pressure':
        return 'pressure'
    return 'candidate' if key[-1] == 'candidate' else 'baseline'


def _stored_key(value):
    return tuple(_stored_key(part) for part in value) if isinstance(value, list) else value


def _snapshot(db, out):
    with transaction(db) as con:
        # Recovery may initialize attempts. Refuse incomplete storage here
        # so inspecting a rejected proposal cannot create a table.
        con.execute('SELECT 1 FROM attempts LIMIT 0')
        _check(con, restart=True)
        auth, rows = reconcile(con)
        incidents = dict(con.execute('SELECT key, reason FROM incidents'))
    # Even on authority drift, report only the original schedule's identities.
    for row in rows:
        k = _stored_key(json.loads(row['key']))
        if row['key'] in incidents:
            out['void'][k] = incidents[row['key']]
        if row['state'] == 'completed':
            receipt = json.loads(row['receipt'])
            receipt['key'] = k
            out['completed'][k] = receipt
        elif row['state'] in ('reserved', 'intent'):
            out['reservations'][k] = row['worst']
        elif row['state'] == 'withheld':
            out['withheld'].append(k)
    return auth, rows


def _review(s, plan, out):
    completed = out['completed']
    receipts = {k: _hash(r) for k, r in completed.items()}
    bundles = {skill: dict(skill=skill, locks=[], stopped=False, receipts=receipts)
               for skill in ('R4', 'R5')}
    grades = [k for k in completed if k[0] == 'grade' and k not in out['void']]
    _require(s['archive'].keys() == set(grades), 'private archive')
    for key in grades:
        result = s['archive'][key]
        _require(_hash(result) == completed[key]['digest'], 'grade receipt')
        skill = key[2][4][:2]
        bundle = bundles[skill]
        if result['status'] == 'locked':
            bundle['locks'].append(result)
        else:
            bundle['stopped'] = True
            out['stops'][skill] = result
    decisions = decide(list(bundles.values()), plan)
    tables = {}
    for identity in s['campaign']['inventory'].values():
        keys = [k for k in plan if k[0] == identity]
        verdicts = decisions[keys[0][4][:2]]['verdicts']
        reps = [dict(model=k[3], case=k[4], rep=k[5], arm=k[6], receipt=completed[k],
                     void=k in out['void'], verdict=verdicts.get(k), cost_usd=completed[k]['actual']/1_000_000)
                for k in keys if k in completed]
        stamp = dict(suite=identity[0], suite_hash=identity[1], round=keys[0][1], run_id='fixture')
        run = dict(stamp=stamp, reps=reps, receipts=receipts,
                   withheld=[k for k in keys if k in out['withheld']])
        runs = [run, *s.get('extra_runs', {}).get(identity, [])]
        tables[identity] = coverage(s['suites'][identity], runs, keys, s['report'])
        _require(all(not r['reps'] and not r.get('withheld') for r in runs[1:]), 'outside records')
    out.update(decisions=decisions, coverage=tables)
    return bundles


def _prompt(s, key, bundle, out):
    target = _target(key)
    skill, phase, arm = target[4][:2], target[2], target[-1]
    req = s['requests'][key]
    action = 'pilot' if len(key) == 3 else 'run'
    _require((req['action'], req['arm']) == (action, arm), 'substitution')
    expected = dict(req['expected'], skill=skill, action=action, key=key,
                    inventory=s['campaign']['inventory'])
    if phase == 'pressure' or arm == 'candidate':
        prior = bundle['locks'][phase == 'pressure']
        expected.update(evidence=prior['evidence'], locked=True, allowed=True)
        if phase == 'pressure':
            expected.update(wording_suite=expected['inventory'][skill, 'wording'],
                            wording_round=target[1], wording_pass=True, wording_locked=True)

    def source(selected):
        out['materializations'] += 1
        out['candidate_reads'] += int(selected == 'candidate')
        return s['sources'][key](selected)

    out['hash_reads'] += 1
    _require(sha256(req['patch']).hexdigest() == expected['candidate'], 'patch')
    out['prompts'][key] = render(dict(req, expected=expected), source, s['build'])
    out['events'].append(('render', key))


def _check_batch(s, key, plan, completed):
    batch, private, _ = s['batches'][key]
    target = key[2]
    keys = [k for k in plan if k[0] == target[0] and _stage(k) == _stage(target)]
    _require(batch['stage'] == _stage(target) and [r['key'] for r in batch['records']] == keys,
             'grade batch')
    items = private['items']
    public = s['sheets'][key]
    task = s['requests'][target]['task'].decode()
    _require(len(items) == len(public)
             and {sheet['label'] for sheet in public} == items.keys(), 'anonymous batch')
    for sheet in public:
        label = sheet['label']
        item = items[label]
        _require(sheet == dict(label=label, task=task, rubric=item['rubric'], reply=item['reply'])
                 and item['task'] == task, 'anonymous sheet')
    for row in batch['records']:
        k = row['key']
        _require(k in completed and encode(row['receipt']) == encode(completed[k])
                 and row['task'].encode() == s['requests'][k]['task'], 'unrecorded original')
        history = {name: row.get(name) for name in ('position', 'timestamp', 'settings')}
        _require(_hash(history) == s['history'][k], 'private history')


def _play(s, db, out, keys, plan, rows, bundles):
    campaign = s['campaign']
    events = out['events']
    for key, row in zip(keys, rows, strict=True):
        if row['state'] in ('completed', 'withheld'):
            continue
        if key != keys[0]:
            _require(keys[0] in out['completed'] and keys[0] not in out['void'], 'clean probe')
        if s.get('interrupt') == (key, 'before'):
            return 'interrupted'
        _require(_matches(s.get('submitted', {}).get(key, key), key), 'next request')
        target = _target(key)
        skill, stage = target[4][:2], _stage(target)
        bundle = bundles[skill]
        decision = out['decisions'][skill]
        allowed = {'baseline': True, 'candidate': decision['eligible'],
                   'pressure': decision['pressure']}
        if bundle['stopped'] or not allowed[stage]:
            withhold(db, campaign, key)
            out['withheld'].append(key)
            events.append(('withhold', key))
            continue
        if row['state'] == 'queued':
            used = len(out['completed'])
            spent = sum(r['actual'] for r in out['completed'].values())
            _require(used < campaign['calls'] and spent + row['worst'] <= campaign['money'],
                     'aggregate budget')
        if key[0] == 'grade':
            _check_batch(s, key, plan, out['completed'])
        if len(key) == 7 or key[0] == 'pilot':
            _prompt(s, key, bundle, out)
        if row['state'] == 'queued':
            reserve(db, campaign, key)
            events.append(('reserve', key))
            out['reservations'][key] = row['worst']
        if s.get('interrupt') == (key, 'reserve'):
            return 'interrupted'
        advance(db, key, 'intent')
        events.append(('intent', key))
        events.append(('dispatch', key))
        out['dispatches'] += 1
        if s.get('interrupt') == (key, 'dispatch'):
            return 'interrupted'
        receipt = s['receipts'][key]
        if key in s.get('incidents', {}):
            reason = s['incidents'][key]
            with transaction(db) as con:
                con.execute('INSERT INTO incidents VALUES (?,?)', (encode(key), reason))
            out['void'][key] = reason
        elif key[0] == 'grade':
            result = lock(*deepcopy(s['batches'][key]))
            _require(_hash(result) == receipt['digest'], 'grade result')
        advance(db, key, 'receipt', receipt)
        events.append(('receipt', key))
        del out['reservations'][key]
        out['completed'][key] = receipt
        if key[0] == 'grade' and key not in out['void']:
            s['archive'][key] = result
            events.append((result['status'], key))
            bundles = _review(s, plan, out)
        if key in s.get('incidents', {}):
            advance(db, key, 'stop')
            events.append(('stop', key))
            out['reason'] = s['incidents'][key]
            return 'hold'
        if s.get('interrupt') == (key, 'receipt'):
            return 'interrupted'
    return 'complete'


def simulate(scenario: dict, db: Path) -> dict:
    """Run a synthetic trace. Never renew implicitly or retry a possible send."""
    out = dict(events=[], dispatches=0, candidate_reads=0, materializations=0,
               hash_reads=0, prompts={}, external_calls=0, registration_authorized=False,
               reservations={}, completed={}, withheld=[], coverage={}, decisions={},
               stops={}, void={}, gates=GATES, next_dispatch=None, status='hold')
    try:
        restart = 'renewed' in scenario
        if restart:
            auth, rows = _snapshot(db, out)
        campaign = scenario['campaign']
        digest, *_, keys = _freeze(campaign)
        if restart:
            _require(auth['digest'] == digest, 'changed authority')
        plan = [k for k in keys if len(k) == 7]
        _require(keys[0][0] == 'probe', 'isolation probe')
        # A grade closes each contiguous scored batch before the next one.
        pending = None
        for k in keys:
            if k[0] in ('pilot', 'probe'):
                continue
            target = _target(k)
            group = target[0], _stage(target)
            if k[0] == 'grade':
                _require(group == pending, 'grade placement')
                pending = None
            else:
                _require(pending in (None, group), 'missing grade')
                pending = group
        _require(pending is None and sum(k[0] == 'grade' for k in keys) == 6, 'grading')
        if not restart:
            initialize(db, campaign)
            with transaction(db) as con:
                con.execute('CREATE TABLE incidents (key TEXT PRIMARY KEY, reason TEXT) STRICT')
        state = recover(db, scenario.get('renewed', True))
        if not restart:
            _, rows = _snapshot(db, out)
        bundles = _review(scenario, plan, out)
        if out['void']:
            state = 'hold'
        if state == 'resume':
            state = _play(scenario, db, out, keys, plan, rows, bundles)
            _review(scenario, plan, out)
        out['status'] = state
    except (ValueError, KeyError, TypeError) as error:
        out.update(reason=str(error), decisions={}, coverage={})
    if out['status'] == 'hold':
        for decision in out['decisions'].values():
            decision.update(owner_review=False, pressure=False, eligible=False)
    out['spent'] = sum(r['actual'] for r in out['completed'].values())
    out['scored'] = sum(len(k) == 7 and k not in out['void'] for k in out['completed'])
    return out
