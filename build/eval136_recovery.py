"""Durable transitions for the synthetic recorder. No dispatch or retry.

Call recover on restart. A renewable pause (2) blocks both reserve and
intent until renewal. A permanent stop (1) preserves the original evidence.
The trusted fixture supplies renewal and gates each remaining action.
"""

from hashlib import sha256
import json
from pathlib import Path

from eval136_gate import _digest, _require
from eval136_schedule import _amount, encode, reconcile, transaction


def _identity(key):
    def valid(item):
        if type(item) is tuple:
            return all(valid(part) for part in item)
        return type(item) in (int, str)

    _require(type(key) is tuple and valid(key), 'key')
    return encode(key)


def _validate(record, row, *, stored=False):
    _require(type(record) is dict and record.keys() == {'key', 'actual', 'digest', 'calls'},
             'receipt')
    key = encode(record['key']) if stored else _identity(record['key'])
    _require(key == row['key'] and _amount(record['calls']) == 1, 'receipt identity')
    _require(_amount(record['actual']) <= row['worst'], 'charge')
    _digest(record['digest'])


def _seal(actual, text):
    return sha256(f'{actual}:{text}'.encode()).hexdigest()


def _check(con, *, restart=False):
    auth, rows = reconcile(con)
    _require(auth['stopped'] in (0, 1, 2), 'stop state')
    # A second record of intent survives accidental edits to the action
    # state. An unsettled attempt has a null seal. Trust the fixture store,
    # including its history, against deliberate replacement or rollback.
    con.execute('CREATE TABLE IF NOT EXISTS attempts (key TEXT PRIMARY KEY, seal TEXT) STRICT')
    attempts = dict(con.execute('SELECT key, seal FROM attempts'))
    calls = spent = 0
    pending = None
    for row in rows:
        key, state = row['key'], row['state']
        actual, text = row['actual'], row['receipt']
        if pending is not None:
            _require(state == 'queued', 'order')
        if state == 'completed':
            _require(text and attempts.pop(key, None) == _seal(actual, text), 'receipt seal')
            if restart:
                _validate(json.loads(text), row, stored=True)
            _require(_amount(actual) <= row['worst'], 'settlement')
            calls += 1
            spent += actual
            continue
        _require(actual is None and text is None, 'unexpected settlement')
        if state == 'withheld':
            continue
        _require(state in ('reserved', 'intent', 'queued'), 'action state')
        if pending is None:
            pending = row
        if state == 'intent':
            _require(key in attempts and attempts.pop(key) is None, 'intent')
        if state != 'queued':
            calls += 1
            spent += row['worst']
    _require(not attempts and calls <= auth['calls'] and spent <= auth['money'], 'holds')
    return auth['stopped'], pending


def _stop(con, value=1):
    con.execute('UPDATE authority SET stopped=? WHERE id=1', (value,))


def advance(db: Path, key: tuple, event: str, receipt: dict | None = None) -> None:
    """Persist intent before recorder access or settle that intent exactly once."""
    with transaction(db) as con:
        try:
            stopped, row = _check(con)
            identity = _identity(key)
            _require(type(event) is str and (event == 'receipt' or receipt is None), 'event')
            if event == 'stop':
                _require(con.execute('SELECT 1 FROM actions WHERE key=?', (identity,)).fetchone(),
                         'stop key')
                _stop(con)
                return
            _require(row is not None and row['key'] == identity, 'pending key')
            if event == 'intent':
                _require(row['state'] == 'reserved', 'reservation')
                if not stopped:
                    con.execute('INSERT INTO attempts VALUES (?,NULL)', (identity,))
                    con.execute("UPDATE actions SET state='intent' WHERE key=?", (identity,))
                    return
                reason = 'Campaign paused'
            else:
                _require(not stopped and event == 'receipt' and row['state'] == 'intent',
                         'intent required')
                _validate(receipt, row)
                text = encode(receipt)
                con.execute('UPDATE attempts SET seal=? WHERE key=?', (_seal(receipt['actual'], text), identity))
                con.execute("UPDATE actions SET state='completed',actual=?,receipt=? WHERE key=?",
                            (receipt['actual'], text, identity))
                return
        except (ValueError, RecursionError) as error:
            _stop(con)
            reason = str(error)
    # Raising inside the transaction would roll back the stop too.
    raise ValueError(reason)


def recover(db: Path, renewed: bool) -> str:
    """Reconcile before reuse. Never release a possibly sent reservation."""
    _require(type(renewed) is bool, 'renewal')
    try:
        with transaction(db) as con:
            try:
                stopped, row = _check(con, restart=True)
            except (ValueError, RecursionError):
                _stop(con)
                return 'hold'
            if stopped == 1 or (row is not None and row['state'] == 'intent'):
                _stop(con)
                return 'hold'
            if row is None:
                return 'complete'
            _stop(con, 0 if renewed else 2)
            return 'resume' if renewed else 'hold'
    except ValueError:
        return 'hold'
