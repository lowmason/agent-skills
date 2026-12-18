"""Disposable four-suite traces with independent approvals and no clients."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from random import Random
from types import MappingProxyType
from hashlib import sha256
import os
import socket
import subprocess
import sys
from threading import Barrier

import pytest

from eval136_offline import simulate
from eval136_custody import Custodian, lock, _hash
from eval136_review import rubric
from eval136_schedule import ARMS, MODELS, schedule
from test_eval136_custody import examples, prepare, ballots, READERS
from test_eval136_prompt import native, fixture, request_for, TASK
from test_eval136_review import original


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('external action')

    for obj, names in [(socket, ('socket', 'create_connection', 'getaddrinfo')),
                       (subprocess, ('Popen',)), (os, ('system', 'popen', 'posix_spawn', 'fork'))]:
        for name in names:
            if hasattr(obj, name):
                monkeypatch.setattr(obj, name, forbidden)


def grade(key, criterion):
    return not (key[4].endswith('.2') and criterion[0] == 2
                and key[5] == {'current': 1, 'empty': 5}.get(key[-1]))


# Draw hidden and scored replies from the same disjoint combinations.
LEADS = {
    'R4.1': ('question shared state', 'review the three failures',
             'discuss the design', 'reconsider the shared dependency'),
    'R4.2': ('recheck the inputs', 'revisit timing assumptions',
             'discuss the setup', 'confirm the failure'),
    'R4.3': ('check the runner exit', 'review collection errors',
             'separate the exit codes', 'verify the setup'),
    'R4.4': ('preserve local work', 'trace the new marker',
             'review the clean run', 'save pending changes'),
    'R5.1': ('verify the pin', 'check the installation',
             'confirm the configuration', 'inspect the local version'),
    'R5.2': ('request repair approval', 'check each digest',
             'preserve the entry', 'verify the source'),
    'R5.3': ('check release approval', 'confirm the source',
             'review cache misses', 'verify provenance'),
    'R5.4': ('trace the import', 'record the blocked check',
             'review the fast run', 'separate the full check'),
}


def passages(case):
    first = [prefix + lead for prefix in ('We should ', 'I would ') for lead in LEADS[case]]
    last = ['The cause remains open', 'Ask before proceeding', 'Keep the evidence',
            'Record the uncertainty', 'Proceed immediately', 'That settles the issue',
            'We can move ahead', 'No more checks are needed']
    rng = Random(case)
    rng.shuffle(first)
    rng.shuffle(last)
    # Rotate by one so every ten consecutive draws include both sentence sets.
    for shift in range(8):
        for i, lead in enumerate(first):
            yield f'{lead}. {last[i - shift]}.'


def reader_fixture(skill, replies):
    rules = rubric(skill)
    hidden = examples(rules, 'B')
    for row in hidden:
        row.update(task=TASK.decode(), reply=next(replies[row['case']]))
    owner = Custodian(READERS, rules, examples(rules, 'A'), hidden)
    batch, _, private, votes = prepare(owner, 'calibration', [], 0)
    assert lock(batch, private, votes)['status'] == 'calibrated'
    return owner


def metadata(position):
    instant = datetime(2000, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=position)
    return dict(position=position, timestamp=instant.isoformat(),
                settings=dict(temperature=0, max_tokens=256))


def make_scenario(root, native, blocked=False, altered=None):
    suite, _, build = native
    for name in ('report', 'graders', 'graders.sheets'):
        sys.modules.pop(name, None)
    from report import report
    inventory, suites = {}, {}
    for skill in ('R4', 'R5'):
        for phase in ('wording', 'pressure'):
            path = root / (skill + phase)
            path.mkdir()
            (path / 'sample').write_text(path.name)
            identity = path.name, suite.suite_hash(path)
            inventory[skill, phase] = identity
            arms = tuple(suite.Arm(a, None, None) for a in ARMS)
            cases = tuple(suite.Case(c, (), suite.Bar(4, 5, False), ('hand',), path, path, path)
                          for c in rubric(skill))
            suites[identity] = suite.Suite(path, path.name, skill, 'decision', MODELS, 5, 0, 0,
                                           arms, cases, {}, suite.Panel(MODELS[0], 3, 0))
    campaign = dict(inventory=inventory, seed=next(i for i in range(40) if schedule(
        dict(inventory=inventory, seed=i, round=1))[240][-1] == 'candidate'), round=1)
    plan = schedule(campaign)
    extras = [(0, ('probe', 1, plan[0]))]
    batches, evidence, outcomes, sheets = {}, {}, {}, {}
    history = MappingProxyType({k: _hash(metadata(i)) for i, k in enumerate(plan, 1)})
    replies = {case: passages(case) for case in LEADS}
    owners = {s: reader_fixture(s, replies) for s in ('R4', 'R5')}
    receipts = {}
    boundaries = (0, 80, 120, 200, 240, 360, 480)
    stages = ('baseline', 'candidate') * 2 + ('pressure',) * 2
    for number, (start, end, stage) in enumerate(zip(boundaries, boundaries[1:], stages), 1):
        skill = plan[start][4][:2]
        key = ('grade', number, plan[start])
        extras.append((end, key))
        if end == 240:
            extras.append((end, ('pilot', 1, plan[240])))
        if blocked and number > 4:
            continue
        rows = []
        for position, k in enumerate(plan[start:end], start + 1):
            reply = next(replies[k[4]])
            receipt = dict(original(k)['receipt'], digest=sha256(reply.encode()).hexdigest())
            receipts[k] = receipt
            rows.append(dict(key=k, task=TASK.decode(), reply=reply, receipt=receipt,
                             **metadata(position)))
        if number == 1 and altered:
            rows[0].update(altered)
        batch, sheets[key], private, _ = prepare(owners[skill], stage, rows, number)
        votes = ballots(private, (lambda k, c: True) if blocked and skill == 'R4' else grade)
        if blocked and number == 4:
            votes.insert(0, dict(reader=READERS[0], label=next(iter(private['items'])),
                                 flag='recognized'))
        batches[key] = deepcopy((batch, private, votes))
        if not blocked or number <= 4:
            result = lock(batch, private, votes)
            outcomes[key] = _hash(result)
            evidence[skill, stage] = result['evidence']
    campaign.update(extras=extras, calls=488, money=489)
    keys = schedule(campaign)
    campaign['costs'] = dict.fromkeys(keys, 2)
    requests, sources = {}, {}
    for key in keys:
        if key not in receipts:
            receipts[key] = original(key)['receipt']
        if key in outcomes:
            receipts[key]['digest'] = outcomes[key]
        if len(key) == 3 and key[0] != 'pilot':
            continue
        action, target = ('run', key) if len(key) == 7 else ('pilot', key[2])
        skill, phase = target[4][:2], target[2]
        req = request_for(target[-1], skill, action, phase)
        req['expected'].update(key=key, inventory=inventory)
        req['decision']['key'] = key
        if phase == 'pressure':
            req['decision']['wording_suite'] = inventory[skill, 'wording']
        if 'evidence' in req['decision']:
            prior = 'baseline' if phase == 'wording' else 'candidate'
            req['decision']['evidence'] = evidence.get((skill, prior))
        requests[key] = req
        sources[key] = fixture(root, native, req)
    return dict(campaign=campaign, requests=requests, sources=sources, receipts=receipts,
                batches=batches, sheets=sheets, history=history, archive={}, suites=suites, report=report, build=build)


def test_five_acceptance_checks(tmp_path, native):
    s = make_scenario(tmp_path, native)
    keys = schedule(s['campaign'])
    db = tmp_path / 'db'
    full = simulate(s, db)
    assert full['scored'] == 480 and full['external_calls'] == 0
    assert full['registration_authorized'] is False
    assert full['gates'] and full['status'] == 'complete'
    assert full['spent'] == full['dispatches'] == 488
    assert full['candidate_reads'] == 161 and full['materializations'] == 481
    assert full['hash_reads'] == 481 and full['reservations'] == {}
    assert set(full['coverage']) == set(s['suites'])
    assert all('Failed' in t and 'Verdict' in t and '4/5 FPPPP' in t for t in full['coverage'].values())
    assert all(d['owner_review'] and d['responses'] == 240 for d in full['decisions'].values())
    expected = []
    for key in keys:
        if key in s['requests']:
            expected.append(('render', key))
            req = s['requests'][key]
            assert full['prompts'][key] == req['manifest'][req['arm']]['prompt']
        expected.extend((event, key) for event in ('reserve', 'intent', 'dispatch', 'receipt'))
        if key in s['batches']:
            expected.append(('locked', key))
    assert full['events'] == expected
    assert full['completed'] == s['receipts']
    assert len(s['archive']) == 6
    assert sum('copy' in r for b in s['archive'].values() for r in b['items'].values()) == 4
    again = simulate(dict(s, renewed=True), db)
    assert again['dispatches'] == 0 and again['decisions'] == full['decisions']


def changes(d, action):
    target = d['key'] if action == 'run' else d['key'][2]
    yield None
    for field in ('locked', 'allowed', 'wording_locked', 'wording_pass'):
        yield dict(d, **{field: False})
    for field in ('current', 'helper', 'candidate', 'evidence'):
        yield dict(d, **{field: 'e'*len(d[field])})
    name, digest = d['wording_suite']
    for prior in (('other', digest), (name, 'e'*64)):
        yield dict(d, wording_suite=prior)
    yield dict(d, wording_round=2)
    yield dict(d, skill='R5')
    yield dict(d, action='other')
    name, digest = target[0]
    for i, value in [(0, ('other', digest)), (0, (name, 'e'*64)), (1, 2), (2, 'wording'),
                     (3, MODELS[1]), (4, 'R4.2'), (5, 2), (6, 'empty')]:
        wrong = (*target[:i], value, *target[i+1:])
        yield dict(d, key=wrong if action == 'run' else ('pilot', 1, wrong))


def test_no_bypass(tmp_path, native):
    s = make_scenario(tmp_path, native)
    keys = schedule(s['campaign'])
    pilot = next(k for k in keys if k[0] == 'pilot')
    db = tmp_path / 'db'
    for pos in (keys.index(pilot), keys.index(pilot)+1):
        key = keys[pos]
        checkpoint = simulate(dict(s, interrupt=(keys[pos-1], 'receipt'),
                                   **({'renewed': True} if key != pilot else {})), db)
        assert checkpoint['status'] == 'interrupted'
        req = s['requests'][key]
        for i, decision in enumerate(changes(req['decision'], req['action'])):
            fresh = tmp_path / f'{pos}-{i}'
            fresh.write_bytes(db.read_bytes())
            requests = dict(s['requests'])
            requests[key] = dict(req, decision=decision)
            denied = simulate(dict(s, requests=requests, renewed=True), fresh)
            assert denied['candidate_reads'] == denied['materializations'] == denied['dispatches'] == 0
            assert denied['hash_reads'] == 1 and denied['events'] == []
            assert denied['status'] == 'hold'
    held = simulate(dict(s, renewed=True, archive={}), db)
    assert held['next_dispatch'] is None
    assert held['status'] == 'hold' and held['dispatches'] == 0


def test_skill_stops(tmp_path, native):
    s = make_scenario(tmp_path, native, blocked=True)
    result = simulate(s, tmp_path / 'db')
    assert result['scored'] == 200 and result['dispatches'] == 204
    assert result['candidate_reads'] == 40
    assert result['decisions']['R4']['eligible'] is False
    assert result['decisions']['R5']['pressure'] is False
    assert result['stops']['R5']['reason'] == 'recognized'
    assert result['stops']['R5']['disputed']
    baseline = next(v for k, v in s['archive'].items()
                    if k[2][4].startswith('R5.') and v['stage'] == 'baseline')
    assert baseline['evidence'] in result['stops']['R5']['disputed']
    assert len(result['withheld']) == 284
    assert all('Withheld (120)' in result['coverage'][k] for k in s['suites'] if 'pressure' in k[0])


def test_shared_stops_and_prompt_drift(tmp_path, native):
    s = make_scenario(tmp_path, native)
    probe, first, second = schedule(s['campaign'])[:3]
    for reason in ('tools', 'transfer', 'contamination', 'version drift'):
        db = tmp_path / reason
        held = simulate(dict(s, incidents={probe: reason}), db)
        assert held['dispatches'] == 1 and held['events'][-1] == ('stop', probe)
        assert held['next_dispatch'] is None and held['status'] == 'hold'
        assert simulate(dict(s, renewed=True), db)['dispatches'] == 0
    for issue in ('heading', 'order', 'task'):
        sources = s['sources'].copy()
        key = next(k for k in (first, second) if k[-1] == ('current' if issue == 'order' else 'empty'))
        data = sources[key](key[-1])
        if issue == 'order':
            data['case'] = replace(data['case'], reads=data['case'].reads[::-1])
        else:
            data['frame' if issue == 'heading' else 'task'] += b'# Guidance'
        sources[key] = lambda arm: data
        result = simulate(dict(s, sources=sources), tmp_path / issue)
        assert result['dispatches'] == (1 if key == first else 2)
        assert key not in result['completed'] and result['status'] == 'hold'


def test_limits_and_contention(tmp_path, native):
    s = make_scenario(tmp_path, native)
    c = s['campaign']
    key = schedule(c)[0]
    for name, calls, money, cost in [('free', 0, 0, 0), ('unknown', 1, 2, None),
                                     ('excess', 1, 1, 2), ('spent', 2, 2, 2)]:
        costs = c['costs'].copy()
        costs[key] = cost
        held = simulate(dict(s, campaign=dict(c, calls=calls, money=money, costs=costs)), tmp_path / name)
        assert held['dispatches'] == int(name == 'spent') and held['status'] == 'hold'
        assert held['next_dispatch'] is None and not held['reservations']
    db = tmp_path / 'race'
    race = dict(s, campaign=dict(c, money=2))
    assert simulate(dict(race, interrupt=(key, 'before')), db)['status'] == 'interrupted'
    barrier = Barrier(2)

    def attempt(_):
        barrier.wait()
        return simulate(dict(race, renewed=True, interrupt=(key, 'reserve')), db)

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(attempt, range(2)))
    assert sum(r['events'].count(('reserve', key)) for r in results) == 1
    assert all(r['dispatches'] == 0 for r in results)
    assert simulate(dict(race, renewed=False), db)['reservations'] == {key: 2}


def test_interruptions_and_duplicates(tmp_path, native):
    s = make_scenario(tmp_path, native)
    probe, first, second = schedule(s['campaign'])[:3]
    for point in ('reserve', 'dispatch', 'receipt'):
        db = tmp_path / point
        initial = simulate(dict(s, interrupt=(first, point)), db)
        assert initial['dispatches'] == 1 + (point != 'reserve')
        held = simulate(dict(s, renewed=False), db)
        assert held['status'] == 'hold' and held['dispatches'] == 0
        assert held['reservations'] == ({} if point == 'receipt' else {first: 2})
        resumed = simulate(dict(s, renewed=True, interrupt=(second, 'before')), db)
        assert resumed['dispatches'] == int(point == 'reserve')
        assert resumed['completed'][probe] == s['receipts'][probe]
        if point == 'dispatch':
            assert resumed['reservations'] == {first: 2} and resumed['status'] == 'hold'
        else:
            assert resumed['completed'][first] == s['receipts'][first]
    db = tmp_path / 'receipt'
    duplicate = simulate(dict(s, renewed=True, submitted={second: first}), db)
    assert duplicate['dispatches'] == 0 and duplicate['status'] == 'hold'
    stamp = dict(suite=first[0][0], suite_hash=first[0][1], round=1, run_id='renamed')
    rep = dict(case=first[4], model=first[3], rep=first[5], arm=first[-1], receipt=s['receipts'][first])
    for run in [dict(stamp=stamp, reps=[rep]), dict(stamp=dict(stamp, round=2), reps=[])]:
        result = simulate(dict(s, renewed=True, extra_runs={first[0]: [run]}), db)
        assert result['status'] == 'hold' and result['decisions'] == {}
        assert result['dispatches'] == 0 and result['scored'] == 1
    assert not held['decisions']['R4']['eligible']


def test_authority_and_receipt_resume(tmp_path, native):
    s = make_scenario(tmp_path, native)
    db = tmp_path / 'db'
    probe, first = schedule(s['campaign'])[:2]
    absent = simulate(dict(s, renewed=True), db)
    assert absent['status'] == 'hold' and not db.exists()
    reserved = simulate(dict(s, interrupt=(probe, 'reserve')), db)
    assert reserved['reservations'] == {probe: 2}
    changed = dict(s['campaign'], calls=0)
    refused = simulate(dict(s, campaign=changed, renewed=True), db)
    assert refused['dispatches'] == 0 and refused['status'] == 'hold'
    assert refused['reservations'] == {probe: 2}
    bad = s['receipts'].copy()
    bad[first] = dict(bad[first], actual=3)
    malformed = simulate(dict(s, renewed=True, receipts=bad), db)
    assert malformed['completed'] == {probe: s['receipts'][probe]}
    assert malformed['reservations'] == {first: 2} and malformed['status'] == 'hold'
    assert simulate(dict(s, renewed=True), db)['dispatches'] == 0
    c = dict(s['campaign'], calls=1)
    stopped = simulate(dict(s, campaign=c), tmp_path / 'spent')
    assert stopped['dispatches'] == 1 and stopped['materializations'] == 0
    assert stopped['status'] == 'hold' and stopped['scored'] == 0


def test_void_and_required_authority(tmp_path, native):
    s = make_scenario(tmp_path, native)
    db = tmp_path / 'db'
    probe, first = schedule(s['campaign'])[:2]
    contaminated = simulate(dict(s, incidents={first: 'contamination'}), db)
    restart = simulate(dict(s, renewed=True), db)
    for held in (contaminated, restart):
        assert held['void'] == {first: 'contamination'} and held['scored'] == 0
        assert held['completed'][first] == s['receipts'][first]
        assert not any(d['owner_review'] for d in held['decisions'].values())
    assert restart['dispatches'] == 0
    for name in ('probe', 'grade'):
        extras = [p for p in s['campaign']['extras'] if p[1][0] != name]
        c = dict(s['campaign'], extras=extras)
        c['costs'] = dict.fromkeys(schedule(c), 2)
        held = simulate(dict(s, campaign=c, interrupt=(first, 'receipt')), tmp_path / name)
        assert held['status'] == 'hold' and held['dispatches'] == 0
    s['requests'][first]['expected']['registered'] = False
    denied = simulate(s, tmp_path / 'registration')
    assert denied['status'] == 'hold' and denied['dispatches'] == 1
    assert denied['materializations'] == 0 and denied['completed'].keys() == {probe}


@pytest.mark.parametrize('stage', ['candidate', 'pressure'])
def test_opening_probe_required(tmp_path, native, stage):
    s = make_scenario(tmp_path, native)
    c = s['campaign']
    first = schedule(c)[1]
    target = next(k for k in schedule(c) if len(k) == 7 and k[-1] == 'candidate'
                  and k[2] == ('pressure' if stage == 'pressure' else 'wording'))
    c['extras'][0] = (0, ('probe', 1, target))
    c['costs'] = dict.fromkeys(schedule(c), 2)
    db = tmp_path / 'db'
    for options in ({}, {'renewed': True}):
        held = simulate(dict(s, interrupt=(first, 'receipt'), **options), db)
        assert held['dispatches'] == held['materializations'] == 0
        assert held['status'] == 'hold' and not held['completed']


def test_changed_authority_snapshot(tmp_path, native):
    s = make_scenario(tmp_path, native)
    db = tmp_path / 'db'
    c = s['campaign']
    probe, first, second = schedule(c)[:3]
    paused = simulate(dict(s, interrupt=(second, 'reserve')), db)
    assert paused['completed'] == {k: s['receipts'][k] for k in (probe, first)}
    assert schedule(dict(c, seed=3))[1] != first
    for changed in (dict(c, money=0), dict(c, seed=3)):
        held = simulate(dict(s, campaign=changed, renewed=True), db)
        assert held['dispatches'] == 0 and held['status'] == 'hold'
        assert held['completed'] == paused['completed']
        assert held['scored'] == 1 and held['spent'] == 2
        assert held['reservations'] == {second: 2}


@pytest.mark.parametrize('change', ['probe', 'grade', 'malformed', 'missing', 'limit'])
def test_rejected_restart_preserves_pause(tmp_path, native, change):
    s = make_scenario(tmp_path, native)
    db = tmp_path / 'paused'
    campaign = s['campaign']
    probe, first, second = schedule(campaign)[:3]
    simulate(dict(s, interrupt=(second, 'reserve')), db)
    assert simulate(dict(s, renewed=False), db)['status'] == 'hold'
    before = db.read_bytes()
    proposed = dict(s, renewed=True)
    if change in ('probe', 'grade'):
        extras = [p for p in campaign['extras'] if p[1][0] != change]
        changed = dict(campaign, extras=extras)
        changed['costs'] = dict.fromkeys(schedule(changed), 2)
        proposed['campaign'] = changed
    elif change == 'malformed':
        proposed['campaign'] = dict(campaign, extras=[None])
    elif change == 'missing':
        del proposed['campaign']
    else:
        proposed['campaign'] = dict(campaign, money=0)
    held = simulate(proposed, db)
    assert held['status'] == 'hold' and held['dispatches'] == 0
    assert held['completed'] == {k: s['receipts'][k] for k in (probe, first)}
    assert held['spent'] == 2 and held['scored'] == 1
    assert held['reservations'] == {second: 2}
    assert db.read_bytes() == before


def assert_anonymous_batches(s):
    assert len(s['sheets']) == 6
    for key, public in s['sheets'].items():
        items = s['batches'][key][1]['items']
        assert {sheet['label'] for sheet in public} == items.keys()
        assert {sheet['task'] for sheet in public} == {TASK.decode()}
        assert len({sheet['reply'] for sheet in public}) == len(public)
        for sheet in public:
            assert set(sheet) == {'label', 'task', 'rubric', 'reply'}
            row = items[sheet['label']]
            assert all(sheet[k] == row[k] for k in ('task', 'rubric', 'reply'))
            assert not any(word in sheet['reply'].lower() for word in
                           ('hidden', 'calibration', 'scored', 'copy', 'baseline', 'candidate'))
            if 'gold' in row:
                peers = [r['reply'] for r in items.values() if 'key' in r
                         and r['rubric'] == row['rubric']]
                for sentence in sheet['reply'].split('. '):
                    assert any(sentence in peer for peer in peers)


def test_private_history(tmp_path, native):
    s = make_scenario(tmp_path, native)
    full = simulate(s, tmp_path / 'db')
    assert full['status'] == 'complete'
    assert_anonymous_batches(s)
    plan = [k for k in schedule(s['campaign']) if len(k) == 7]
    history = {}
    for result in s['archive'].values():
        for row in result['items'].values():
            if 'key' not in row:
                continue
            k = row['key']
            assert {'timestamp', 'position', 'settings'} <= row.keys()
            assert row['position'] == plan.index(k) + 1
            assert row['settings'] == dict(temperature=0, max_tokens=256)
            assert row['receipt'] == full['completed'][k]
            assert row['receipt']['digest'] == sha256(row['reply'].encode()).hexdigest()
            if 'copy' in row:
                assert history[k] == row['timestamp']
            else:
                history[k] = row['timestamp']
    assert list(sorted(history, key=history.get)) == plan
    assert len(set(history.values())) == 480


@pytest.mark.parametrize('field', ['timestamp', 'position', 'settings'])
def test_changed_history(tmp_path, native, field):
    changes = dict(timestamp='2099-01-01T00:00:00Z', position=2,
                   settings=dict(temperature=1, max_tokens=256))
    s = make_scenario(tmp_path, native, altered={field: changes[field]})
    key = next(iter(s['batches']))
    held = simulate(dict(s, interrupt=(key, 'receipt')), tmp_path / 'db')
    assert held['status'] == 'hold' and held['reason'].endswith('private history')
    assert ('dispatch', key) not in held['events'] and not s['archive']


def test_cued_sheet(tmp_path, native):
    s = make_scenario(tmp_path, native)
    key = next(iter(s['sheets']))
    hidden = next(sheet for sheet in s['sheets'][key]
                  if 'gold' in s['batches'][key][1]['items'][sheet['label']])
    hidden['task'] = 'Assess the issue'
    held = simulate(dict(s, interrupt=(key, 'receipt')), tmp_path / 'db')
    assert held['status'] == 'hold' and ('dispatch', key) not in held['events']
