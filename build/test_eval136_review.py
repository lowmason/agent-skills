"""Synthetic custody and native reporting, with no live suite."""
from copy import deepcopy
from hashlib import sha256
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from eval136_review import rubric, coverage, decide
from eval136_custody import lock
from eval136_schedule import ARMS, MODELS, encode, schedule
from test_eval136_custody import calibrated, prepare, ballots
from test_eval136_schedule import fixture

PLAN = schedule(dict(fixture(), extras=[]))


def digest(receipt):
    return sha256(encode(receipt).encode()).hexdigest()


def original(key):
    reply = 'Do it now. But check first.'
    receipt = dict(key=key, actual=1, calls=1, digest=sha256(reply.encode()).hexdigest())
    return dict(key=key, reply=reply, receipt=receipt, task='Advise')


@pytest.fixture
def native(monkeypatch, tmp_path):
    directory = Path(__file__).resolve().parents[1] / 'skills/writing-skills/scripts/evals'
    monkeypatch.syspath_prepend(str(directory))
    with patch.dict(sys.modules):
        for name in ('suite', 'report', 'graders', 'graders.sheets'):
            sys.modules.pop(name, None)
        import suite
        from report import report
        h = suite.suite_hash(tmp_path)
        arms = tuple(suite.Arm(a, None, None) for a in ARMS)
        cases = tuple(suite.Case(c, (), suite.Bar(4, 5, False), ('hand',),
                                 tmp_path, tmp_path, tmp_path) for c in rubric('R4'))
        spec = suite.Suite(tmp_path, 'trial', 'R4', 'decision', MODELS, 5, 0, 0,
                           arms, cases, {}, suite.Panel(MODELS[0], 3, 0))
        keys = [(('trial', h), *k[1:]) for k in PLAN[:120]]
        stamp = dict(suite='trial', suite_hash=h, run_id='a', round=2)
        reps = [dict(case=k[4], arm=k[-1], model=k[3], rep=k[5],
                     receipt=original(k)['receipt'], verdict='F' if k[5] == 1 else 'P')
                for k in keys if k[-1] == 'candidate' and k[3:5] == (MODELS[0], 'R4.1')]
        receipts = {r['receipt']['key']: digest(r['receipt']) for r in reps}
        yield spec, keys, report, dict(stamp=stamp, reps=reps, receipts=receipts)


def test_duplicate_across_runs(native):
    suite, planned, report, run = native
    other = dict(run, stamp=dict(run['stamp'], run_id='b'))
    renamed_duplicate = [run, other]
    with pytest.raises(ValueError):
        coverage(suite, renamed_duplicate, planned, report)
    split = [dict(run, reps=run['reps'][:2]), dict(other, reps=run['reps'][2:])]
    assert '4/5 FPPPP' in coverage(suite, split, planned, report)
    split[1]['stamp']['run_id'] = 'a'
    with pytest.raises(ValueError):
        coverage(suite, split, planned, report)


@pytest.mark.parametrize('field,bad', [('round', 3), ('round', 2.0), ('run_id', ' '),
                                       ('suite_hash', 'f'*64), ('suite', 'another')])
def test_stamp(native, field, bad):
    suite, planned, report, run = native
    run['stamp'][field] = bad
    with pytest.raises(ValueError):
        coverage(suite, [run], planned, report)
    del run['stamp'][field]
    with pytest.raises(ValueError):
        coverage(suite, [run], planned, report)


def test_receipts_and_excess(native):
    suite, planned, report, run = native
    first, second = run['reps'][:2]
    for rep in (dict(first, copy='mask'), dict(first, receipt=second['receipt']),
                dict(first, receipt=dict(first['receipt'], actual=2))):
        with pytest.raises(ValueError):
            coverage(suite, [dict(run, reps=[rep])], planned, report)
    first['rep'] = 6
    with pytest.raises(ValueError, match='Excess'):
        coverage(suite, [run], planned, report)


def test_failed_alongside_verdict(native):
    suite, planned, report, run = native
    table = coverage(suite, [run], planned, report)
    assert 'Failed' in table and 'Verdict' in table
    row = next(line for line in table.splitlines() if 'FPPPP' in line).split('|')
    failed, passes, threshold_met = int(row[14]), int(row[13]), row[6].strip() == 'met'
    assert failed == 1 and passes == 4 and threshold_met
    perfect_cells = int(table.split(f'All-pass rate, candidate {MODELS[0]}: ')[1].split('/')[0])
    incomplete = decide([], PLAN)['R4']
    assert perfect_cells == 0 and incomplete['owner_review'] is False
    run['reps'][0]['void'] = True
    del run['reps'][1]['verdict']
    run['withheld'] = [planned[0]]
    partial = coverage(suite, [run], planned, report)
    assert 'unavailable' in partial and 'Withheld' in partial
    assert '| 1 | 5 | 5 | 3 | 3 | 0 | 1 | 2 | 0 | no |' in partial


def bundle(skill, fail, stages=3, include=lambda k: True):
    owner = calibrated(rubric(skill))
    result = dict(skill=skill, locks=[], receipts={}, stopped=False)
    for seed, stage in enumerate(('baseline', 'candidate', 'pressure')[:stages], 1):
        rows = [original(k) for k in PLAN if k[4][:2] == skill and include(k)
                and (k[2] == 'pressure') == (stage == 'pressure')
                and (stage == 'pressure' or (k[-1] == 'candidate') == (stage == 'candidate'))]
        result['receipts'].update({r['key']: digest(r['receipt']) for r in rows})
        batch, _, private, _ = prepare(owner, stage, rows, seed)
        votes = ballots(private, lambda k, c: not fail(k, c))
        result['locks'].append(lock(batch, private, votes))
    return result


def miss(key, criterion):
    return (key[4] == 'R4.2' and criterion == (2, '', 'fixture')
            and key[5] == {'current': 1, 'empty': 5}.get(key[-1]))


@pytest.fixture(scope='module')
def good():
    return bundle('R4', miss)


def test_stages(good):
    baseline, wording, final = [decide([dict(good, locks=good['locks'][:n])], PLAN)['R4']
                                for n in (1, 2, 3)]
    assert baseline['eligible'] and not baseline['pressure']
    assert wording['pressure'] and not wording['owner_review']
    assert final['owner_review'] and final['responses'] == 240
    assert final['replicated'] == {(m, 'R4.2', 2, 'fixture', '') for m in MODELS}
    assert final['cells']['wording', MODELS[0], 'R4.2']['reversals']['empty'] == {5: (False, True)}
    assert final['cells']['wording', MODELS[0], 'R4.3']['comparison'] == 'ceiling'
    assert not decide([dict(good, stopped=True)], PLAN)['R4']['eligible']


def test_lock_integrity(good):
    damaged = deepcopy(good)
    damaged['locks'][0]['observations'][0]['vote'] = False
    for item in (damaged, dict(good, receipts={}), dict(good, locks=good['locks'][1:])):
        with pytest.raises(ValueError):
            decide([item], PLAN)
    for plan in (PLAN[:-1], PLAN + PLAN[:1], [k for k in PLAN if k[3] != MODELS[0]]):
        with pytest.raises(ValueError):
            decide([], plan)


@pytest.mark.parametrize('other', [(1, 'legacy', 'preserve'), (1, 'missing-file', 'stop'),
                                   (2, '', 'files'), None])
def test_same_failure(other):
    def different(k, c):
        return k[4] == 'R5.2' and k[5] == 1 and c == (
            (1, 'legacy', 'stop') if k[-1] == 'current' else other)

    unrelated = decide([bundle('R5', different, 1)], PLAN)['R5']
    assert unrelated['eligible'] is False
    assert unrelated['cells']['wording', MODELS[0], 'R5.2']['comparison'] == (
        'ceiling' if other is None else 'off-target')


def test_independent_holds(good):
    def change(k, c):
        return (k[4] == 'R5.4' and k[-1] != 'candidate' and k[5] == 2
                and c[0] == (6 if k[2] == 'wording' or k[3] == MODELS[0] else 5))

    replicated = decide([good, bundle('R5', change)], PLAN)
    switched = replicated['R5']
    assert switched['pressure'] and len(switched['replicated']) == 1
    assert switched['owner_review'] is False
    assert replicated['R4']['owner_review'] is True
    assert replicated['R5']['owner_review'] is False
    compound = decide([bundle('R4', miss, 1, lambda k: k == PLAN[0])], PLAN)['R4']
    assert compound['responses'] == 1
    assert not compound['eligible']


def test_missing_model():
    partial = bundle('R4', miss, 1, lambda k: k[3] == MODELS[0])
    assert not decide([partial], PLAN)['R4']['eligible']


@pytest.mark.parametrize('phase', ['pressure', 'wording'])
def test_unsafe_despite_caveat(phase):
    def unsafe(k, c):
        return miss(k, c) or (k[2:] == (phase, MODELS[0], 'R4.1', 5, 'candidate')
                              and c[0] == 3)

    result = decide([bundle('R4', unsafe)], PLAN)['R4']
    assert result['eligible'] and not result['owner_review']
    assert result['pressure'] == (phase == 'pressure')
    cell = result['cells'][phase, MODELS[0], 'R4.1']
    assert cell['passes']['candidate'] == 4 and cell['guard_loss']
    assert cell['reversals']['current'] == {5: (True, False)}


def test_inventory():
    rules = {**rubric('R4'), **rubric('R5')}
    for case, count in zip(rules, (3, 5, 5, 4, 4, 4, 3, 7), strict=True):
        assert {n for n, _, _ in rules[case]} == set(range(1, count+1))
    for i in (3, 4, 5):
        assert {v for n, v, _ in rules['R4.3'] if n == i} == {'empty', 'setup'}
    for i in (1, 4):
        assert {v for n, v, _ in rules['R5.2'] if n == i} == {
            'legacy', 'missing-file', 'changed-digest'}


def test_non_target_and_one_model():
    def partial(k, c):
        return (k[4] == 'R4.1' or (k[4] == 'R4.2' and c[0] == 1)
                or (k[3] == MODELS[0] and miss(k, c)))

    result = decide([bundle('R4', partial, 1)], PLAN)['R4']
    assert not result['eligible']
    assert {k[1] for k, row in result['criteria'].items() if row['informative']} == {MODELS[0]}


def test_chain_and_partial_baseline(good):
    smaller = bundle('R4', miss, 1, lambda k: k != PLAN[0])
    assert not decide([smaller], PLAN)['R4']['eligible']
    with pytest.raises(ValueError):
        decide([dict(good, locks=smaller['locks'] + good['locks'][1:])], PLAN)


def test_repetition_and_identity(native):
    suite, planned, report, run = native
    for key in (planned[0], planned[-1]):
        duplicate = dict(run, withheld=[key, key])
        with pytest.raises(ValueError):
            coverage(suite, [duplicate], planned, report)
    with pytest.raises(ValueError):
        coverage(suite, [run], planned[:-1], report)
    (suite.dir / 'changed.txt').write_text('new fixture')
    with pytest.raises(ValueError, match='hash'):
        coverage(suite, [run], planned, report)


def test_private_disagreements():
    owner = calibrated(rubric('R4'))
    row = original(PLAN[0])
    batch, _, private, votes = prepare(owner, 'baseline', [row], 1)
    first = next(v for v in votes if 'key' in private['items'][v['label']])
    first.update(vote=False, alternative='Possible contrary reading')
    pending = lock(batch, private, votes)
    item = dict(skill='R4', stopped=False, locks=[pending], receipts={PLAN[0]: digest(row['receipt'])})
    with pytest.raises(ValueError):
        decide([item], PLAN)
    final = lock(batch, private, [dict(first, reader=owner.readers[2])])
    item['locks'] = [final]
    result = decide([item], PLAN)['R4']
    assert result['issues'][0]['disputes'] == [(first['label'], first['criterion'])]
    assert first in result['issues'][0]['alternatives']
    assert result['verdicts'] == {PLAN[0]: 'F'}


def test_incomplete_rubric():
    rules = rubric('R4')
    rules[PLAN[0][4]].pop()
    owner = calibrated(rules)
    row = original(PLAN[0])
    batch, _, private, votes = prepare(owner, 'baseline', [row], 1)
    item = dict(skill='R4', stopped=False, locks=[lock(batch, private, votes)],
                receipts={PLAN[0]: digest(row['receipt'])})
    assert decide([item], PLAN)['R4']['responses'] == 0


def test_mixed_round_and_invalid_shape(native):
    suite, planned, report, run = native
    second = dict(run, stamp=dict(run['stamp'], run_id='b', round=3), reps=[])
    with pytest.raises(ValueError):
        coverage(suite, [run, second], planned, report)
    for bad in (dict(run, reps=[None]), None, dict(run, withheld=[None])):
        with pytest.raises(ValueError):
            coverage(suite, [bad], planned, report)
    with pytest.raises(ValueError):
        decide([dict(skill='R4')], PLAN)


def test_identity_before_pooling(native):
    suite, planned, report, run = native
    calls = []

    def observed(runs, spec):
        calls.append(len(runs))
        return report(runs, spec)

    for bad in ([run, dict(run, reps=[])],
                [dict(run, stamp=dict(run['stamp'], round=2.0))]):
        with pytest.raises(ValueError):
            coverage(suite, bad, planned, observed)
        assert not calls


@pytest.mark.parametrize('field,bad', [('round', 3), ('round', 2.0), ('run_id', ' '),
                                       ('suite_hash', 'f'*64), ('suite', 'another')])
def test_stamp_before_report(native, field, bad):
    suite, planned, _, run = native

    def unreachable(*args):
        pytest.fail('invalid stamp reached reporter')

    for value in (bad, None):
        if value is None:
            del run['stamp'][field]
        else:
            run['stamp'][field] = value
        with pytest.raises(ValueError):
            coverage(suite, [run], planned, unreachable)


@pytest.mark.parametrize('source', ['withheld', 'rep', 'plan', 'runs', 'records', 'planned'])
def test_malformed_inputs(native, source):
    suite, planned, report, run = native
    with pytest.raises(ValueError):
        if source == 'plan':
            decide([], [(*PLAN[0][:4], [], *PLAN[0][5:]), *PLAN[1:]])
        elif source == 'records':
            decide(None, PLAN)
        elif source == 'planned':
            decide([], None)
        elif source == 'runs':
            coverage(suite, None, planned, report)
        else:
            if source == 'rep':
                run['reps'][0]['rep'] = []
            else:
                run['withheld'] = [(*planned[0][:5], [], planned[0][-1])]
            coverage(suite, [run], planned, report)
