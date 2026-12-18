from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from threading import Barrier

import pytest

from eval136_schedule import initialize, reserve, schedule, transaction, withhold


def fixture(**limits):
    inventory = {(s, p): (s+p, ch * 64)
                 for s, pair in zip(('R4', 'R5'), ('ab', 'cd'))
                 for p, ch in zip(('wording', 'pressure'), pair)}
    campaign = dict(inventory=inventory, seed=21, round=2)
    scored = schedule(campaign)
    campaign['extras'] = [(0, ('probe', 1, scored[0])), (0, ('grade', 1, scored[-1])),
                          (80, ('pilot', 1, scored[80]))]
    campaign.update(calls=500, money=5000, costs=dict.fromkeys(schedule(campaign), 5))
    campaign.update(limits)
    return campaign


def test_blocks():
    campaign = fixture()
    keys = schedule(campaign)
    assert keys == schedule(campaign)
    assert keys[82] == ('pilot', 1, keys[83])
    scored = [k for k in keys if len(k) == 7]
    assert len(scored) == len(set(scored)) == 480
    assert {k[3] for k in scored} == {'claude-opus-5-5', 'claude-sonnet-5-5'}
    assert {k[4] for k in scored} == {f'R{s}.{n}' for s in (4, 5) for n in range(1, 5)}
    changed = schedule(dict(campaign, extras=[], seed=22))
    assert scored[:80] != changed[:80] and scored[240:] != changed[240:]
    for start in (0, 120):
        for i in range(40):
            left, right = scored[start+2*i:start+2*i+2]
            last = scored[start+80+i]
            assert left[:-1] == right[:-1] == last[:-1]
            assert {left[-1], right[-1]} == {'current', 'empty'}
            assert last[-1] == 'candidate'
    blocks = defaultdict(lambda: defaultdict(list))
    for suite, number, phase, model, case, rep, arm in scored:
        assert suite == campaign['inventory'][case[:2], phase] and number == 2
        blocks[phase, model, case][rep].append(arm)
    assert len(blocks) == 32
    omitted = Counter()
    arms = ('current', 'empty', 'candidate')
    for (phase, _, _), reps in blocks.items():
        assert list(reps) == [1, 2, 3, 4, 5]
        if phase == 'pressure':
            orders = [tuple(row) for row in reps.values()]
            assert len(set(orders)) == 5
            position_counts = [column.count(a) for column in zip(*orders) for a in arms]
            assert all(n in (1, 2) for n in position_counts)
            omitted.update(set(permutations(arms)) - set(orders))
    assert sorted(omitted.values()) == [2, 2, 3, 3, 3, 3]


def settle(db, actual):
    with transaction(db) as con:
        con.execute("UPDATE actions SET state='completed', actual=?, receipt='{}' "
                    "WHERE state='reserved'", (actual,))


def test_aggregate_cap(tmp_path):
    for money, calls, fits in [(8, 2, True), (7, 2, False), (8, 1, False)]:
        campaign = fixture(money=money, calls=calls)
        db = tmp_path / f'{money}-{calls}'
        probe, grade = schedule(campaign)[:2]
        assert probe[2][0] != grade[2][0]
        initialize(db, campaign)
        reserve(db, campaign, probe)
        settle(db, 3)
        if fits:
            reserve(db, campaign, grade)
        else:
            with pytest.raises(ValueError):
                reserve(db, campaign, grade)
    db = tmp_path / 'free'
    zero_calls = fixture(calls=0)
    free_key = schedule(zero_calls)[0]
    zero_calls['costs'][free_key] = 0
    initialize(db, zero_calls)
    with pytest.raises(ValueError):
        reserve(db, zero_calls, free_key)


@pytest.mark.parametrize('same', [False, True])
def test_competing_reservations(tmp_path, same):
    cap = 5
    db = tmp_path / 'db'
    campaign = fixture(money=cap)
    initialize(db, campaign)
    barrier = Barrier(2)

    def attempt(key):
        barrier.wait()
        try:
            reserve(db, campaign, key)
            return 1
        except ValueError:
            return 0

    keys = schedule(campaign)
    with ThreadPoolExecutor(2) as pool:
        successes = sum(pool.map(attempt, [keys[0], keys[0 if same else 1]]))
    with transaction(db) as con:
        reserved, = con.execute("SELECT sum(worst) FROM actions WHERE state='reserved'").fetchone()
    assert successes == 1 and reserved <= cap
    assert reserved == cap


@pytest.mark.parametrize('bad', [None, -1, 0.5, True, 2**63])
@pytest.mark.parametrize('field', ['calls', 'money', 'costs'])
def test_invalid_amounts(tmp_path, bad, field):
    campaign = fixture()
    if field == 'costs':
        campaign[field][schedule(campaign)[-1]] = bad
    else:
        campaign[field] = bad
    with pytest.raises(ValueError):
        initialize(tmp_path / 'db', campaign)


def test_authority(tmp_path):
    db = tmp_path / 'db'
    campaign = fixture()
    first, second, third = schedule(campaign)[:3]
    with pytest.raises(ValueError):
        reserve(db, campaign, first)
    assert not db.exists()
    initialize(db, campaign)
    with pytest.raises(ValueError):
        initialize(db, campaign)
    for change in [dict(seed=22), dict(money=6000), dict(calls=501), dict(round=3),
                   dict(costs={}), dict(costs=campaign['costs'] | {third: 3})]:
        with pytest.raises(ValueError):
            reserve(db, campaign | change, first)
    for key in [second, ('probe', True, third), ('probe', 1.0, third), third]:
        with pytest.raises(ValueError):
            reserve(db, campaign, key)
    reserve(db, campaign, first)
    with pytest.raises(ValueError):
        reserve(db, campaign, second)
    settle(db, 1)
    with pytest.raises(ValueError):
        reserve(db, campaign, first)
    withhold(db, campaign, second)
    with pytest.raises(ValueError):
        reserve(db, campaign, second)
    reserve(db, campaign, third)
    settle(db, 2)
    with transaction(db) as con:
        con.execute('UPDATE authority SET stopped=1')
    with pytest.raises(ValueError):
        reserve(db, campaign, schedule(campaign)[3])


def test_invalid_identity(tmp_path):
    campaign = fixture()
    first = schedule(campaign)[0]
    for change in [dict(inventory={}), dict(round=True), dict(seed=1.0),
                   dict(extras=[(0, first)] * 2), dict(extras=[(481, first)]),
                   dict(extras=[(0, ('other', 1, first[2]))])]:
        with pytest.raises(ValueError):
            schedule(campaign | change)
    costs = campaign['costs']
    costs['probe', True, first[2]] = costs.pop(first)
    with pytest.raises(ValueError):
        initialize(tmp_path / 'db', campaign)


@pytest.mark.parametrize('sql', ['DELETE FROM authority', 'UPDATE authority SET money=6000',
                                 'UPDATE actions SET worst=0 WHERE position=3',
                                 'DELETE FROM actions WHERE position=0'])
def test_drift(tmp_path, sql):
    db = tmp_path / 'db'
    campaign = fixture()
    initialize(db, campaign)
    with transaction(db) as con:
        con.execute(sql)
    with pytest.raises(ValueError):
        reserve(db, campaign, schedule(campaign)[0])


def test_scored_authority(tmp_path):
    campaign = fixture()
    campaign['extras'] = []
    keys = schedule(campaign)
    campaign['costs'] = dict.fromkeys(keys, 1)
    db = tmp_path / 'db'
    initialize(db, campaign)
    first = keys[0]
    alias = (*first[:-2], True, first[-1])
    with pytest.raises(ValueError):
        schedule(campaign | dict(extras=[(0, ('pilot', 1, alias))]))
    with pytest.raises(ValueError):
        reserve(db, campaign, alias)
    with pytest.raises(ValueError):
        reserve(db, campaign | dict(run='other'), first)
    reserve(db, campaign, first)
    with transaction(db) as con:
        con.execute("UPDATE actions SET state='intent' WHERE position=0")
    with pytest.raises(ValueError):
        reserve(db, campaign, keys[1])


def test_withheld_preserves_last_call(tmp_path):
    db = tmp_path / 'db'
    campaign = fixture(calls=1, money=5)
    probe, grade = schedule(campaign)[:2]
    initialize(db, campaign)
    withhold(db, campaign, probe)
    reserve(db, campaign, grade)
    with transaction(db) as con:
        rows = con.execute('SELECT state, actual, receipt FROM actions ORDER BY position LIMIT 2')
        assert list(map(tuple, rows)) == [('withheld', None, None), ('reserved', None, None)]
