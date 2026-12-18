"""Frozen synthetic order and shared microdollar authority. No dispatch.

The fixture gates each action before reserve or permanently withholds it.
extras is a list of (number of scored positions before insertion, action).
Each action wraps a scored target as (purpose, positive sequence, target).
Add costs keyed by every scheduled tuple and calls and money limits before
initialize. Only initialize may create the database.
"""

from contextlib import closing, contextmanager
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import sqlite3

from eval136_gate import _inventory, _matches, _positive, _require


MODELS = ('claude-opus-5-5', 'claude-sonnet-5-5')
ARMS = ('current', 'empty', 'candidate')


def _scored(campaign):
    suites = campaign.get('inventory')
    _inventory(suites)
    number = campaign.get('round')
    _require(_positive(number) and type(campaign.get('seed')) is int, 'round or seed')
    rng = Random(campaign['seed'])
    orders = list(permutations(ARMS))
    rng.shuffle(orders)
    for phase, skill in product(('wording', 'pressure'), ('R4', 'R5')):
        candidates = []
        for model, case in product(MODELS, range(1, 5)):
            prefix = (suites[skill, phase], number, phase, model, f'{skill}.{case}')
            if phase == 'pressure':
                orders.append(orders.pop(0))
                selected = orders[:-1]
                rng.shuffle(selected)
            else:
                selected = [rng.sample(ARMS[:2], 2) for _ in range(5)]
            for rep, arms in enumerate(selected, 1):
                for arm in arms:
                    yield (*prefix, rep, arm)
                if phase == 'wording':
                    candidates.append((*prefix, rep, 'candidate'))
        yield from candidates


def schedule(campaign: dict) -> list[tuple]:
    """Generate scored blocks and insert explicitly frozen unscored actions."""
    _require(type(campaign) is dict, 'campaign')
    scored = list(_scored(campaign))
    extras = campaign.get('extras', [])
    _require(type(extras) is list, 'extras')
    result = []
    cursor = 0
    targets = dict(zip(scored, scored))
    seen = set()
    for item in extras:
        _require(type(item) is tuple and len(item) == 2, 'insertion')
        index, key = item
        _require(type(index) is int and cursor <= index <= len(scored), 'index')
        _require(type(key) is tuple and len(key) == 3, 'action')
        purpose, seq, target = key
        _require(purpose in ('probe', 'grade', 'pilot') and _positive(seq)
                 and (purpose, seq) not in seen, 'purpose or sequence')
        try:
            original = targets[target]
        except (KeyError, TypeError) as error:
            raise ValueError('Invalid target') from error
        _require(_matches(target, original), 'target')
        seen.add((purpose, seq))
        result.extend(scored[cursor:index])
        result.append(key)
        cursor = index
    return result + scored[cursor:]


def encode(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True)


def _amount(value):
    _require(type(value) is int and 0 <= value < 2**63, 'limit or cost')
    return value


def _digest(seed, calls, money, rows):
    return sha256(encode([seed, calls, money, rows]).encode()).hexdigest()


def _freeze(campaign):
    keys = schedule(campaign)
    required = {'inventory', 'seed', 'round', 'calls', 'money', 'costs'}
    _require(required <= campaign.keys() <= required | {'extras'}, 'campaign fields')
    calls, money = _amount(campaign['calls']), _amount(campaign['money'])
    costs = campaign['costs']
    _require(type(costs) is dict and len(costs) == len(keys), 'cost coverage')
    # Tuple lookup alone would accept a bool or float in place of repetition 1.
    expected = dict(zip(keys, keys))
    _require(all(k in expected and _matches(k, expected[k]) for k in costs), 'cost identity')
    rows = [(i, encode(k), _amount(costs[k])) for i, k in enumerate(keys)]
    seed = str(campaign['seed'])
    return _digest(seed, calls, money, rows), seed, calls, money, rows, keys


@contextmanager
def transaction(db: Path):
    """Reopen existing state under the writer lock, including reads."""
    try:
        with closing(sqlite3.connect(db.absolute().as_uri() + '?mode=rw', uri=True)) as con:
            con.row_factory = sqlite3.Row
            with con:
                con.execute('BEGIN IMMEDIATE')
                yield con
    except sqlite3.Error as error:
        raise ValueError('Unavailable campaign state') from error


def initialize(db: Path, campaign: dict) -> None:
    digest, seed, calls, money, rows, _ = _freeze(campaign)
    try:
        db.touch(exist_ok=False)
    except OSError as error:
        raise ValueError('Cannot create new campaign') from error
    with transaction(db) as con:
        con.execute('''CREATE TABLE authority (
            id INTEGER PRIMARY KEY CHECK(id=1), digest TEXT, seed TEXT,
            calls INTEGER, money INTEGER, stopped INTEGER DEFAULT 0) STRICT''')
        con.execute('''CREATE TABLE actions (
            position INTEGER PRIMARY KEY, key TEXT UNIQUE, worst INTEGER,
            state TEXT DEFAULT 'queued', actual INTEGER, receipt TEXT) STRICT''')
        con.execute('INSERT INTO authority VALUES (1,?,?,?,?,0)', (digest, seed, calls, money))
        con.executemany('INSERT INTO actions(position,key,worst) VALUES (?,?,?)', rows)


def reconcile(con):
    """Check immutable rows and authority before consuming mutable state."""
    auth = con.execute('SELECT * FROM authority WHERE id=1').fetchone()
    _require(auth is not None, 'authority')
    rows = con.execute('SELECT * FROM actions ORDER BY position').fetchall()
    digest = _digest(auth['seed'], auth['calls'], auth['money'], [r[:3] for r in rows])
    _require(auth['digest'] == digest, 'schedule digest')
    return auth, rows


def _take(db, campaign, key, state):
    digest, _, calls, money, _, keys = _freeze(campaign)
    with transaction(db) as con:
        auth, rows = reconcile(con)
        _require(auth['digest'] == digest and auth['stopped'] == 0, 'authorization')
        spent = used = 0
        pending = None
        for row in rows:
            if row['state'] == 'queued':
                if pending is None:
                    pending = row
                continue
            # A reserved or intent row holds its entire worst cost and one
            # call. With one outstanding action it blocks every next action.
            _require(pending is None and row['state'] in ('completed', 'withheld'), 'order')
            if row['state'] == 'completed':
                _require(_amount(row['actual']) <= row['worst'] and row['receipt'], 'settlement')
                spent += row['actual']
                used += 1
        _require(pending is not None and type(key) is tuple, 'next action')
        position = pending['position']
        _require(_matches(key, keys[position]), 'next key')
        if state == 'reserved':
            _require(used < calls and spent + pending['worst'] <= money, 'aggregate cap')
        con.execute('UPDATE actions SET state=? WHERE position=?', (state, position))


def reserve(db: Path, campaign: dict, key: tuple) -> None:
    _take(db, campaign, key, 'reserved')


def withhold(db: Path, campaign: dict, key: tuple) -> None:
    _take(db, campaign, key, 'withheld')
