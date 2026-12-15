"""skills/writing-skills/scripts/evals/ spend-ledger tests: the cap, the file and a changed cap."""

import json

import pytest

import ledger


@pytest.fixture(autouse=True)
def scratch(tmp_path, monkeypatch):
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(tmp_path))
    return tmp_path


def test_scratch_root_follows_the_environment(scratch):
    assert ledger.scratch_root() == scratch


def test_ledger_stops_when_spent_plus_worst_case_passes_the_cap():
    book = ledger.Ledger('demo', 1.00)
    book.add('probe', 0.60)
    with pytest.raises(ledger.SpendCap) as info:
        book.check(0.50, 'run')
    assert str(info.value) == 'spent $0.60 + next batch $0.50 > cap $1.00'
    book.check(0.40, 'run')


def test_ledger_survives_a_new_process(scratch):
    ledger.Ledger('demo', 1.00).add('probe', 0.25)
    again = ledger.Ledger('demo', 1.00)
    assert again.spent() == pytest.approx(0.25)
    data = json.loads((scratch / 'demo' / 'ledger.json').read_text())
    assert data['cap_usd'] == 1.00
    assert data['entries'][0]['command'] == 'probe'
    assert data['entries'][0]['cost_usd'] == 0.25
    assert 'when' in data['entries'][0]


def test_a_new_ledger_writes_nothing_until_used(scratch):
    ledger.Ledger('demo', 1.00).check(0.10, 'run')
    assert not (scratch / 'demo' / 'ledger.json').exists()


def test_a_changed_cap_is_logged(scratch):
    ledger.Ledger('demo', 1.00).add('probe', 0.25)
    book = ledger.Ledger('demo', 2.00)
    book.check(1.00, 'run')
    data = json.loads((scratch / 'demo' / 'ledger.json').read_text())
    assert data['cap_usd'] == 2.00
    assert data['entries'][-1]['command'] == 'cap 1.0 -> 2.0'
    assert data['entries'][-1]['cost_usd'] == 0
    assert book.spent() == pytest.approx(0.25)


def test_a_batch_that_reaches_the_cap_exactly_is_allowed():
    book = ledger.Ledger('demo', 1.00)
    book.add('probe', 0.60)
    book.check(0.40, 'run')
