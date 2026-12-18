"""Synthetic crash boundaries on reopened campaign files."""

import pytest

from eval136_recovery import advance, recover
from eval136_schedule import encode, initialize, reserve, schedule, transaction, withhold


def start(db, *, reserved=True):
    inventory = {(s, p): (s+p, ch * 64)
                 for s, pair in zip(('R4', 'R5'), ('ab', 'cd'))
                 for p, ch in zip(('wording', 'pressure'), pair)}
    campaign = dict(inventory=inventory, seed=21, round=1)
    keys = schedule(campaign)
    campaign.update(calls=2, money=7, costs=dict.fromkeys(keys, 5))
    initialize(db, campaign)
    if reserved:
        reserve(db, campaign, keys[0])
    return campaign, keys[0], keys[1]


def receipt(key):
    return dict(key=key, actual=2, digest='d'*64, calls=1)


def first(db):
    with transaction(db) as con:
        return tuple(con.execute(
            'SELECT state,worst,actual,receipt FROM actions WHERE position=0'
        ).fetchone())


def test_interrupt_boundaries(tmp_path):
    unsent = tmp_path/'unsent'
    campaign, key, following = start(unsent)
    assert recover(unsent, False) == 'hold'
    assert recover(unsent, True) == 'resume'
    assert recover(unsent, True) == 'resume'
    assert first(unsent) == ('reserved', 5, None, None)
    advance(unsent, key, 'intent')
    assert first(unsent) == ('intent', 5, None, None)
    assert recover(unsent, True) == 'hold'

    ambiguous = tmp_path/'ambiguous'
    start(ambiguous)
    worst = 5
    sends = []
    advance(ambiguous, key, 'intent')
    sends.append(key)
    assert recover(ambiguous, True) == 'hold'
    assert recover(ambiguous, True) == 'hold'
    with pytest.raises(ValueError):
        advance(ambiguous, key, 'intent')
        sends.append(key)
    held = first(ambiguous)[1] if first(ambiguous)[0] == 'intent' else 0
    assert sends == [key] and held == worst
    with pytest.raises(ValueError):
        reserve(ambiguous, campaign, following)

    settled = tmp_path/'settled'
    start(settled)
    advance(settled, key, 'intent')
    advance(settled, key, 'receipt', receipt(key))
    completed_before = first(settled)
    assert completed_before == ('completed', 5, 2, encode(receipt(key)))
    assert recover(settled, False) == 'hold'
    assert recover(settled, True) == 'resume'
    completed_after = first(settled)
    assert completed_after == completed_before
    reserve(settled, campaign, following)


@pytest.mark.parametrize('change', [
    {}, {'actual': None}, {'actual': -1}, {'actual': True}, {'actual': 6},
    {'calls': True}, {'calls': 0}, {'calls': 2}, {'digest': 'missing'},
    {'key': ()}, {'extra': 1},
])
def test_invalid_receipt(tmp_path, change):
    db = tmp_path/'campaign'
    _, key, _ = start(db)
    advance(db, key, 'intent')
    record = receipt(key)
    if change:
        record.update(change)
    else:
        del record['actual']
    with pytest.raises(ValueError):
        advance(db, key, 'receipt', record)
    with pytest.raises(ValueError):
        advance(db, key, 'receipt', receipt(key))
    assert recover(db, True) == 'hold'
    assert first(db) == ('intent', 5, None, None)


@pytest.mark.parametrize('event', ['stop', 'intent', 'duplicate', 'conflict'])
def test_final_stop(tmp_path, event):
    db = tmp_path/'campaign'
    campaign, key, following = start(db)
    advance(db, key, 'intent')
    advance(db, key, 'receipt', receipt(key))
    if event == 'stop':
        advance(db, key, event)
    else:
        with pytest.raises(ValueError):
            if event == 'intent':
                advance(db, key, event)
            else:
                record = receipt(key)
                if event == 'conflict':
                    record['digest'] = 'e'*64
                advance(db, key, 'receipt', record)
    assert recover(db, True) == 'hold'
    with pytest.raises(ValueError):
        reserve(db, campaign, following)
    assert first(db) == ('completed', 5, 2, encode(receipt(key)))


@pytest.mark.parametrize('reserved', [True, False])
def test_pending_renewal(tmp_path, reserved):
    db = tmp_path/'campaign'
    campaign, key, _ = start(db, reserved=reserved)
    assert recover(db, False) == 'hold'
    with pytest.raises(ValueError):
        if reserved:
            advance(db, key, 'intent')
        else:
            reserve(db, campaign, key)
    assert recover(db, True) == 'resume'
    if not reserved:
        reserve(db, campaign, key)
    advance(db, key, 'intent')
    with pytest.raises(ValueError):
        advance(db, key, 'intent')
    with pytest.raises(ValueError):
        advance(db, key, 'receipt', receipt(key))


@pytest.mark.parametrize('bad', ['wrong', 'nested', 'event', 'early', 'bool'])
def test_bad_transition(tmp_path, bad):
    db = tmp_path/'campaign'
    _, key, following = start(db)
    alias = dict(wrong=following, nested=(list(key[0]), *key[1:]),
                 bool=(key[0], True, *key[2:]))
    with pytest.raises(ValueError):
        advance(db, alias.get(bad, key), dict(event='retry', early='receipt').get(bad, 'intent'),
                receipt(key) if bad == 'early' else None)
    assert recover(db, True) == 'hold'
    assert first(db) == ('reserved', 5, None, None)


@pytest.mark.parametrize('damage', [
    'DELETE FROM actions WHERE position=479',
    'UPDATE actions SET worst=4 WHERE position=0',
    'UPDATE actions SET actual=1 WHERE position=0',
    "UPDATE actions SET receipt=replace(receipt,'dddd','eeee') WHERE position=0",
    "UPDATE actions SET state='reserved',actual=NULL,receipt=NULL WHERE position=0",
    "UPDATE actions SET state='reserved' WHERE position=2",
    "UPDATE actions SET state='void' WHERE position=1",
    'UPDATE actions SET actual=1 WHERE position=2',
])
def test_reconcile(tmp_path, damage):
    db = tmp_path/'campaign'
    campaign, key, following = start(db)
    advance(db, key, 'intent')
    advance(db, key, 'receipt', receipt(key))
    with transaction(db) as con:
        con.execute(damage)
    assert recover(db, True) == 'hold'
    with pytest.raises(ValueError):
        reserve(db, campaign, following)


def test_missing_and_withheld(tmp_path):
    db = tmp_path/'campaign'
    assert recover(db, True) == 'hold'
    assert not db.exists()
    campaign, key, following = start(db, reserved=False)
    withhold(db, campaign, key)
    reserve(db, campaign, following)
    advance(db, following, 'intent')
    advance(db, following, 'receipt', dict(receipt(following), actual=0))
    assert recover(db, True) == 'resume'
    with transaction(db) as con:
        con.execute("UPDATE actions SET state='withheld' WHERE position>1")
    assert recover(db, True) == 'complete'


@pytest.mark.parametrize('limit', ['calls', 'money'])
def test_excess_hold(tmp_path, limit):
    db = tmp_path/'campaign'
    campaign, _, _ = start(tmp_path/'source')
    campaign[limit] = 0
    initialize(db, campaign)
    with transaction(db) as con:
        con.execute("UPDATE actions SET state='reserved' WHERE position=0")
    assert recover(db, True) == 'hold'


def test_early_receipt_during_pause(tmp_path):
    db = tmp_path/'campaign'
    _, key, _ = start(db)
    assert recover(db, False) == 'hold'
    with pytest.raises(ValueError):
        advance(db, key, 'receipt', receipt(key))
    assert recover(db, True) == 'hold'


def test_exact_worst_cost(tmp_path):
    db = tmp_path/'campaign'
    _, key, _ = start(db)
    record = dict(receipt(key), actual=5)
    advance(db, key, 'intent')
    advance(db, key, 'receipt', record)
    assert recover(db, True) == 'resume'
    assert first(db) == ('completed', 5, 5, encode(record))
