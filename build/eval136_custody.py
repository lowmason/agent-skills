"""Synthetic custody for one skill and round. No persistence or transport.

The trusted fixture keeps the same owner, fixed readers and phase-independent
rubric throughout. Send only the public sheets to readers and only pending
adjudication sheets to the third. Submit incremental private ballots, with
flags first. Keep all results private. A digest detects accidental edits,
not forgery or later quarantine. Check the owner's current stop before use.
"""

from copy import deepcopy
from hashlib import sha256
from random import Random
import re
from uuid import uuid4

from eval136_gate import _digest, _positive, _require
from eval136_recovery import _validate
from eval136_schedule import MODELS, encode


def _hash(value):
    return sha256(encode(value).encode()).hexdigest()


def verified(result):
    """Check a private locked snapshot, independently of current eligibility."""
    return (isinstance(result, dict) and result.get('status') == 'locked'
            and result.get('evidence') == _hash({k: v for k, v in result.items()
                                                 if k != 'evidence'}))


def _text(value):
    return type(value) is str and value.strip()


def _criterion(value):
    return (type(value) is tuple and len(value) == 3 and _positive(value[0])
            and type(value[1]) is str and _text(value[2]))


class Custodian:
    """One trusted fixture per skill. Each stage may be opened only once."""

    def __init__(self, readers, rules, calibration, hidden):
        _require(type(readers) is tuple and len(readers) == 3 and all(map(_text, readers))
                 and len(set(readers)) == 3, 'readers')
        _require(type(rules) is dict and rules, 'rubric')
        for case, criteria in rules.items():
            _require(_text(case) and re.fullmatch(r'R[45]\.[1-4]', case)
                     and type(criteria) is list and criteria and all(map(_criterion, criteria))
                     and len(set(criteria)) == len(criteria), 'criteria')
        _require(len({case[:2] for case in rules}) == 1, 'skill')
        self._readers = readers
        self._rules = deepcopy(rules)
        self._examples = set()
        _require(type(calibration) is list and type(hidden) is list, 'examples')
        for row in calibration + hidden:
            _require(type(row) is dict and {'case', 'gold', 'task', 'reply'} == row.keys(),
                     'example fields')
            case, gold = row['case'], row['gold']
            _require(case in rules and _text(row['task']) and _text(row['reply'])
                     and row['reply'] not in self._examples and type(gold) is list
                     and len(gold) == len(rules[case]) and all(type(v) is bool for v in gold),
                     'calibration example')
            self._examples.add(row['reply'])
        _require({row['case'] for row in calibration} == rules.keys()
                 and {v for row in calibration for v in row['gold']} == {True, False}
                 and hidden, 'calibration coverage')
        self._calibration = deepcopy(calibration)
        self._hidden = deepcopy(hidden)
        self._seeds = set()
        self._archive = {}
        self._active = None
        self._stopped = None

    @property
    def readers(self):
        return self._readers

    @property
    def stopped(self):
        return deepcopy(self._stopped)

    def _originals(self, stage, records):
        arms = {'baseline': ('current', 'empty'), 'candidate': ('candidate',),
                'pressure': ('current', 'empty', 'candidate')}
        _require(type(records) is list and records, 'responses')
        seen = set()
        for row in records:
            _require(type(row) is dict and {'key', 'receipt', 'task', 'reply'} <= row.keys(),
                     'record')
            _require(not {'copy', 'gold', 'repeats'} & row.keys(), 'reserved fields')
            key = row['key']
            _require(type(key) is tuple and len(key) == 7, 'scored key')
            suite, number, phase, model, case, rep, arm = key
            _require(type(suite) is tuple and len(suite) == 2 and _text(suite[0]), 'suite')
            _digest(suite[1])
            _require(_positive(number) and _positive(rep) and rep <= 5 and model in MODELS
                     and phase == ('pressure' if stage == 'pressure' else 'wording')
                     and case in self._rules and arm in arms[stage] and key not in seen,
                     'assignment')
            seen.add(key)
            _validate(row['receipt'], dict(key=encode(key), worst=2**63-1))
            _require(_text(row['task']) and _text(row['reply'])
                     and row['reply'] not in self._examples
                     and sha256(row['reply'].encode()).hexdigest() == row['receipt']['digest'],
                     'reply')
        _require(len({k[:2] for k in seen}) == 1, 'batch identity')
        if stage != 'baseline':
            previous = self._archive['baseline']['observations'][0]['key']
            _require(previous[1] == number and (previous[0] == suite) == (stage == 'candidate'),
                     'prior assignment')
        return deepcopy(records)

    def _copies(self):
        prior = self._archive['baseline']
        repeats = {}
        for vote in prior['votes']:
            repeats.setdefault(vote['label'], []).append(vote)
        # One frozen original per available baseline arm.
        selected = {}
        for label, row in prior['items'].items():
            if 'key' in row:
                selected.setdefault(row['key'][-1], dict(row, copy=label, repeats=repeats[label]))
        return list(selected.values())


def _public(label, row):
    return dict(label=label, task=row['task'], rubric=list(row['rubric']), reply=row['reply'])


def sheets(batch: dict, seed: int) -> tuple[list[dict], dict]:
    _require(type(batch) is dict and isinstance(batch.get('owner'), Custodian)
             and {'stage', 'records'} <= batch.keys(), 'batch')
    owner, stage, records = batch['owner'], batch['stage'], batch['records']
    stages = ('calibration', 'baseline', 'candidate', 'pressure')
    _require(not owner.stopped and owner._active is None and len(owner._archive) < len(stages)
             and stage == stages[len(owner._archive)], 'custody stage')
    _require(type(seed) is int and seed not in owner._seeds, 'batch seed')
    rng = Random(seed)
    if stage == 'calibration':
        _require(records == [], 'calibration batch')
        rows = deepcopy(owner._calibration)
    else:
        rows = owner._originals(stage, records)
        if stage == 'candidate':
            rows.extend(owner._copies())
        _require(owner._hidden, 'fresh hidden check')
        rows.append(owner._hidden.pop(rng.randrange(len(owner._hidden))))
    rng.shuffle(rows)
    items = {}
    for row in rows:
        case = row['key'][4] if 'key' in row else row['case']
        items[uuid4().hex] = dict(row, rubric=owner._rules[case])
    key = dict(stage=stage, items=items)
    owner._active = (key, deepcopy(records), {}, [])
    owner._seeds.add(seed)
    return [_public(k, v) for k, v in items.items()], deepcopy(key)


def _ballot(vote, row, readers, calibration, received, issued):
    """Return a stop reason on drift. Reject malformed or premature votes."""
    reader, label = vote['reader'], vote['label']
    if reader not in readers:
        return 'reader substitution'
    criterion = vote.get('criterion')
    _require(_criterion(criterion) and criterion in row['rubric'], 'observation')
    field = 'excerpt' if 'excerpt' in vote else 'omission'
    _require(vote.keys() - {'alternative'} == {'reader', 'label', 'criterion', 'vote', field}
             and type(vote['vote']) is bool and _text(vote[field])
             and (field == 'omission' or vote[field] in row['reply'])
             and _text(vote.get('alternative', 'none')), 'ballot')
    group = received.setdefault((label, criterion), {})
    _require(reader not in group, 'repeat submission')
    if reader == readers[2] and not calibration:
        _require((label, criterion) in issued,
                 'undisputed adjudication')
    group[reader] = vote
    if 'gold' in row and vote['vote'] != row['gold'][row['rubric'].index(criterion)]:
        return 'calibration mismatch'
    for earlier in row.get('repeats', []):
        if (reader, criterion) == (earlier['reader'], earlier['criterion']):
            if vote['vote'] != earlier['vote']:
                return 'repeat drift'


def _tally(key, received, readers):
    observations, disputes, adjudication = [], [], []
    pending = False
    for label, row in key['items'].items():
        for criterion in row['rubric']:
            group = received.get((label, criterion), {})
            if key['stage'] == 'calibration':
                pending |= len(group) != 3
                continue
            if len(group) < 2:
                pending = True
                continue
            winner, second = (group[r] for r in readers[:2])
            if winner['vote'] != second['vote']:
                disputes.append((label, criterion))
                if len(group) < 3:
                    adjudication.append(dict(_public(label, row), rubric=[criterion]))
                    pending = True
                    continue
                if group[readers[2]]['vote'] == second['vote']:
                    winner = second
            if 'gold' not in row and 'copy' not in row:
                number, variant, failure = criterion
                support = 'excerpt' if 'excerpt' in winner else 'omission'
                observations.append(dict(key=row['key'], receipt=_hash(row['receipt']),
                                         observation=number, variant=variant, failure=failure,
                                         vote=winner['vote'], **{support: winner[support]}))
    return pending, observations, disputes, adjudication


def lock(batch: dict, key: dict, votes: list[dict]) -> dict:
    """Accept new private votes only. A dispute stop has no reset interface."""
    _require(type(batch) is dict and isinstance(batch.get('owner'), Custodian)
             and {'stage', 'records'} <= batch.keys(), 'batch')
    owner = batch['owner']
    _require(owner._active is not None and not owner.stopped, 'inactive batch')
    frozen, records, received, flags = owner._active
    _require(key == frozen and batch['stage'] == frozen['stage']
             and batch['records'] == records and type(votes) is list, 'changed batch')
    # Only disputes exported by a previous pending call can be adjudicated.
    issued = {pair for pair, group in received.items()
              if len(group) == 2 and len({v['vote'] for v in group.values()}) == 2}
    received, flags = deepcopy((received, flags))
    calibration = frozen['stage'] == 'calibration'
    for vote in deepcopy(votes):
        _require(type(vote) is dict and vote.get('label') in frozen['items']
                 and 'reader' in vote, 'reader record')
        if 'flag' in vote:
            _require(vote['flag'] in ('topic', 'recognized', 'cue', 'exposed'), 'flag')
            flags.append(vote)
            if vote['flag'] == 'topic' and vote['reader'] in owner.readers:
                continue
            reason = vote['flag']
        else:
            reason = _ballot(vote, frozen['items'][vote['label']], owner.readers,
                             calibration, received, issued)
        if reason:
            owner._stopped = dict(status='disputed', reason=reason, trigger=vote,
                                 observations=[], evidence=None, review_required=True,
                                 recovery_approval_required=True, flags=flags,
                                 disputed=[r['evidence'] for r in owner._archive.values()])
            owner._active = (frozen, records, received, flags)
            return owner.stopped

    pending, observations, disputes, adjudication = _tally(frozen, received, owner.readers)
    if pending:
        owner._active = (frozen, records, received, flags)
        return dict(status='pending', observations=[], disputes=disputes,
                    adjudication=adjudication, evidence=None)
    result = dict(frozen, observations=observations, disputes=disputes, flags=flags,
                  status='calibrated' if calibration else 'locked', readers=owner.readers,
                  votes=[v for group in received.values() for v in group.values()],
                  prior=[r['evidence'] for r in owner._archive.values()])
    result['evidence'] = _hash(result)
    owner._archive[frozen['stage']] = result
    owner._active = None
    return deepcopy(result)
