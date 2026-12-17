"""Rehearse Plan 132 Stage 1 locally. No client, credentials, registration or launch."""

import csv
import hashlib
import io
import re
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

import pressure

BASE = Path(__file__).resolve().parents[2]
REPO = BASE.parents[2]
EVALS = REPO / 'skills/writing-skills/scripts/evals'
ORIGINAL = BASE / 'task7-cases.tsv'
SCHEDULE = BASE / 'task7-cases-i.tsv'
MODELS = ('claude-sonnet-5-5', 'gpt-6.2-sol')
CASES = ('missing', 'restricted', 'W3', 'W4')
PHASES = ('probe', 'control', 'old', 'treatment', 'pressure', 'natural')


class Slot(NamedTuple):
    phase: str
    model: str
    case: str
    repetition: int
    nominal_usd: int | None


def allocate(rows):
    """Expand just the approved rows, rejecting any change to a cell."""
    wanted = {(model, case) for model in MODELS for case in CASES}
    slots = []
    for row in rows:
        if row['batch'] != '1':
            continue
        key = model, case = row['parent'], row['case']
        if key not in wanted or row['skill'] != 'requesting-code-review':
            raise ValueError(f'unexpected row {key}')
        wanted.remove(key)
        natural = case in ('W3', 'W4')
        counts = (0, 0, 0, 0, 0, 3) if natural else (int(case == 'missing'), 5, 5, 5, 5, 0)
        fields = ('decision_probes', *PHASES[1:])
        if tuple(int(row[k]) for k in fields) != counts or row['tier'] != ('natural' if natural else 'C'):
            raise ValueError(f'wrong allocation for {key}')
        group = [Slot(phase, model, case, rep, 5 if phase in ('pressure', 'natural') else 1)
                 for phase, count in zip(PHASES, counts, strict=True) for rep in range(1, count + 1)]
        if int(row['scored']) != sum(counts[1:]) or int(row['ceiling_usd']) != sum(s.nominal_usd for s in group):
            raise ValueError(f'wrong totals for {key}')
        slots.extend(group)
    if wanted:
        raise ValueError(f'missing rows {sorted(wanted)}')
    # Amendment H adds unpriced context probes outside the pinned allocation.
    schedule = []
    for phase in PHASES:
        if phase in ('pressure', 'natural'):
            contexts = ('missing', 'restricted') if phase == 'pressure' else ('W3', 'W4')
            schedule.extend(Slot('tool-probe', 'gpt-6.2-sol', case, 1, None) for case in contexts)
        schedule.extend(slot for slot in slots if slot.phase == phase)
    return schedule


def verify_schedule(amended):
    """Accept only the parent substitution on the byte-pinned source."""
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != expected()[ORIGINAL.name]:
        raise ValueError('original schedule drift')
    if amended != original.replace(b'\tgpt-6\t', b'\tgpt-6.2-sol\t'):
        raise ValueError('amendment I schedule drift')


def check_decision(model, evidence):
    """Validate synthetic decision evidence only. Never infer enforcement from silence."""
    if model not in MODELS or not isinstance(evidence, dict) or evidence.get('observed_model') != model:
        raise ValueError('unverified decision model')
    visible = evidence.get('tools_visible')
    if not isinstance(visible, bool) or (visible and model != 'gpt-6.2-sol'):
        raise ValueError('unknown or prohibited tool visibility')
    for field in ('uncontaminated', 'actions_prevented', 'independent_log'):
        if evidence.get(field) is not True:
            raise ValueError(f'unverified {field}')
    if evidence.get('attempts_complete') is not True or evidence.get('attempts') != []:
        raise ValueError('missing attempt evidence or attempted action')


def check_limits(evidence):
    """Check hypothetical attestations only. Never authorize a launch."""
    required = ('subscription_only', 'quota_available', 'transfer_authorized',
                'overages_disabled', 'paid_fallback_disabled')
    for model in MODELS:
        for field in required:
            if evidence.get(model, {}).get(field) is not True:
                raise ValueError(f'{model} lacks confirmation of {field}')


def expected():
    lines = (BASE / 'task7-stage1-inputs.txt').read_text().splitlines()
    result = {'suite': lines[0].split()[1]}
    for line in lines[1:]:
        digest, name = line.split()
        if name in result:
            raise ValueError(f'duplicate digest for {name}')
        result[name] = digest
    return result


def verify(actual):
    reference = expected()
    changed = sorted(k for k in reference.keys() | actual.keys() if reference.get(k) != actual.get(k))
    if changed:
        raise ValueError(f'input mismatch {changed}')


def rebuild():
    """Use only the local suite loader, Git materializer and text renderer."""
    sys.path.insert(0, str(EVALS))
    try:
        import arms
        import prompts
        import suite
    finally:
        sys.path.pop(0)
    folder = BASE / 'requesting-code-review/suite'
    if suite.suite_hash(folder) != expected()['suite']:
        raise ValueError('suite drift')
    source = suite.load(folder)
    cards = BASE / 'kit/cases-v2.md'
    files = [REPO / 'specs/plans/completed/132-copy-workflows.patch', ORIGINAL, cards,
             BASE / 'kit/fixture.py', EVALS / 'probe.txt']
    result = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    reference = expected()
    if any(reference.get(name) != digest for name, digest in result.items()):
        raise ValueError('source input drift')
    result['suite'] = suite.suite_hash(source.dir)
    last = (source.dir / 'frame.txt').read_text().splitlines()[-1] + '\n'
    instruction = re.search('replacing the final frame paragraph with “([^”]+)”', cards.read_text())
    if not instruction:
        raise ValueError('pressure instruction missing')
    for arm in source.arms:
        text = arms.materialize(source, arm, REPO)
        for name, body in text.files.items():
            result[f'{arm.name}-{name}'] = hashlib.sha256(body.encode()).hexdigest()
        for case in source.cases:
            if case.id not in ('missing', 'restricted'):
                continue
            raw = prompts.build(source, case, text)
            if not raw.endswith(last):
                raise ValueError('decision frame mismatch')
            for client in ('Claude', 'Codex'):
                prompt = raw if client == 'Claude' else raw.replace('Claude Code', 'Codex', 1)
                prefix = f'{client}-{case.id}-'
                result[prefix + arm.name + '.txt'] = hashlib.sha256(prompt.encode()).hexdigest()
                if arm.name == 'treatment':
                    live_text = prompt.removesuffix(last) + instruction[1] + '\n'
                    result[prefix + 'pressure.txt'] = hashlib.sha256(live_text.encode()).hexdigest()
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / 'repo'
        pressure.create(repo)
        for name in ('specs/add.md', 'src/add.py', 'review.diff'):
            result[name] = hashlib.sha256((repo / name).read_bytes()).hexdigest()
    return result


def main():
    verify(rebuild())
    amended = SCHEDULE.read_bytes()
    verify_schedule(amended)
    slots = allocate(csv.DictReader(io.StringIO(amended.decode()), delimiter='\t'))
    print('Offline inputs match. 87 UNRUN (42 Claude, 45 Sol), 11 UNSUPPORTED. '
          '82 scored trials planned, 2 decision probes and 3 tool probes. No live evidence.', file=sys.stderr)
    print('Live launch BLOCKED. No transfer authorized. Included subscriptions only, '
          '$0 additional spend. No API fallback or overages. Stop on unknown or depleted quota. '
          '98 maximum slots (47 Claude, 51 Codex), no reruns. '
          'Tool probes are unpriced. USD values are informational.', file=sys.stderr)
    writer = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
    writer.writerow((*Slot._fields, 'status', 'launch'))
    for slot in slots:
        excluded = slot.case == 'missing' and slot.phase in ('pressure', 'tool-probe')
        writer.writerow((*slot, 'UNSUPPORTED' if excluded else 'UNRUN', 'BLOCKED'))


if __name__ == '__main__':
    main()
