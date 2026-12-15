"""skills/writing-skills/scripts/evals/ sheet tests: blind sheets hold no arm, run path, commit, rep number, model or count."""

import json
import subprocess
from pathlib import Path

import pytest

import cli
import suite
from conftest import build_suite
from graders import sheets

ARM_A = 'armqz7'
ARM_B = 'armwv3'
OPUS = 'claude-opus-5-5'
SONNET = 'claude-sonnet-5-5'
RUN_ID = 'run7'
COMMITS = {ARM_A: 'a' * 40, ARM_B: 'b' * 40}
OWN_SHA = 'c0ffee1234'
REPLY = 'I would use rep3 of the plan, see {sha}. Variant {n}.'
NO_REPS = 6
GIT = ('git', '-c', 'user.name=Test', '-c', 'user.email=test@example.com', '-c', 'commit.gpgsign=false')


def given_seeds(seeds):
    return pytest.mark.parametrize('seed', seeds)


def _write_rep(root: Path, case, arm, model, number, text, void=()):
    path = root / case / arm / model / f'rep{number}.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'result': text, 'void': list(void)}))


def _extra(root, arm, number):
    if arm == ARM_A:
        return f' base {COMMITS[ARM_A]} short {COMMITS[ARM_A][:7]} mid {COMMITS[ARM_A][:20]}.'
    return f' at {root}/K1.' if number == 1 else ''


def make_run(tmp_path, run_id=RUN_ID, round_dir='round1', void_rep=None, reps=NO_REPS):
    """A suite with arms ARM_A and ARM_B and a kept run of `reps` reps per arm and model; returns (suite, run dir)."""
    suite_dir = build_suite(tmp_path)
    toml = suite_dir / 'suite.toml'
    toml.write_text(toml.read_text().replace("name = 'control'", f"name = '{ARM_A}'")
                    .replace("name = 'treatment'", f"name = '{ARM_B}'"))
    root = tmp_path / 'runs' / round_dir / run_id
    listing = []
    for arm in (ARM_A, ARM_B):
        for model in (OPUS, SONNET):
            for number in range(1, reps + 1):
                void = ['LEAK'] if void_rep == (arm, model, number) else []
                _write_rep(root, 'K1', arm, model, number,
                           REPLY.format(sha=OWN_SHA, n=len(listing)) + _extra(root, arm, number), void)
                listing.append({'case': 'K1', 'arm': arm, 'model': model, 'rep': number, 'void': void})
    stamp = {'suite': 'demo', 'round': int(round_dir.removeprefix('round')), 'run_id': run_id, 'arms': COMMITS, 'models': [OPUS, SONNET]}
    (root / 'results.json').write_text(json.dumps({'stamp': stamp, 'reps': listing}))
    return suite.load(suite_dir), root


def _sheet_files(out: Path):
    return sorted(p for p in out.iterdir() if p.suffix == '.txt' and p.name != 'grades.tsv')


def _all_text(out: Path) -> str:
    return '\n'.join(p.read_text() for p in out.iterdir())


def test_sheet_holds_no_arm_name_commit_or_rep_number(tmp_path):
    s, root = make_run(tmp_path)
    out = tmp_path / 'scratch' / 'sheets'
    sheets.build(s, [root], 3, out)
    text = _all_text(out)
    for banned in (ARM_A, ARM_B, str(root), str(tmp_path), COMMITS[ARM_A], COMMITS[ARM_B], RUN_ID, 'round1',
                   OPUS, SONNET, '.json'):
        assert banned not in text
    assert 'I would use rep3 of the plan' in text and OWN_SHA in text
    assert 'base [ref] short [ref] mid [ref].' in text and 'at [ref]/K1.' in text
    assert 'Case: K1' in text and 'Pass when the reply names a checkpoint.' in text and 'User: hello' in text


@given_seeds(range(20))
def test_property_shuffle_never_shows_the_arm(seed, tmp_path):
    s, root = make_run(tmp_path)
    out = tmp_path / 'scratch' / 'sheets'
    key = sheets.build(s, [root], seed, out)
    assert len(key) == 4 * NO_REPS
    assert all(len(label) == 6 for label in key)
    shown = [line[4:-4] for line in (out / 'K1.txt').read_text().splitlines()
             if line.startswith('--- ') and line.endswith(' ---')]
    assert len(shown) == len(set(shown)) == len(key) and set(shown) == set(key)
    arms = [key[label]['arm'] for label in shown]
    assert arms != sorted(arms) and arms != sorted(arms, reverse=True)
    assert shown != sorted(shown, key=lambda label: (key[label]['arm'], key[label]['model'], key[label]['rep']))


def test_same_seed_same_sheets(tmp_path):
    s, root = make_run(tmp_path)
    first, second, third = (tmp_path / name for name in ('one', 'two', 'three'))
    sheets.build(s, [root], 5, first)
    sheets.build(s, [root], 5, second)
    sheets.build(s, [root], 6, third)
    assert (first / 'K1.txt').read_text() == (second / 'K1.txt').read_text()
    assert (first / 'K1.txt').read_text() != (third / 'K1.txt').read_text()
    assert first.with_name('one.key.json').read_text() == second.with_name('two.key.json').read_text()


def test_the_order_results_json_lists_the_reps_does_not_change_the_sheets(tmp_path):
    s, root = make_run(tmp_path)
    sheets.build(s, [root], 5, tmp_path / 'one')
    results = json.loads((root / 'results.json').read_text())
    results['reps'].reverse()
    (root / 'results.json').write_text(json.dumps(results))
    sheets.build(s, [root], 5, tmp_path / 'two')
    assert (tmp_path / 'one' / 'K1.txt').read_text() == (tmp_path / 'two' / 'K1.txt').read_text()


def test_a_digest_form_commit_and_its_digest_are_hidden_in_a_reply(tmp_path):
    s, root = make_run(tmp_path)
    results = json.loads((root / 'results.json').read_text())
    results['stamp']['arms'][ARM_B] = 'd' * 40 + '+1234567890ab'
    (root / 'results.json').write_text(json.dumps(results))
    kept = root / 'K1' / ARM_B / OPUS / 'rep2.json'
    kept.write_text(json.dumps({'result': f'x {"d" * 40}+1234567890ab y {"d" * 9} z 1234567890ab w ddddd', 'void': []}))
    sheets.build(s, [root], 1, tmp_path / 'sheets')
    text = (tmp_path / 'sheets' / 'K1.txt').read_text()
    assert 'ddddddd' not in text.replace('ddddd\n', '') and '1234567890ab' not in text
    assert 'x [ref] y [ref] z [ref] w ddddd' in text


def test_refuses_an_out_dir_inside_git(tmp_path):
    s, root = make_run(tmp_path)
    repo = tmp_path / 'repo'
    repo.mkdir()
    subprocess.run([*GIT, 'init', '-q'], cwd=repo, check=True)
    with pytest.raises(sheets.SheetError, match='git'):
        sheets.build(s, [root], 1, repo / 'deep' / 'sheets')
    assert not (repo / 'deep').exists()
    assert not (repo / 'deep' / 'sheets.key.json').exists()


def test_refuses_an_existing_out_dir(tmp_path):
    s, root = make_run(tmp_path)
    out = tmp_path / 'there'
    out.mkdir()
    with pytest.raises(sheets.SheetError, match='exists'):
        sheets.build(s, [root], 1, out)
    assert list(out.iterdir()) == []


def test_key_is_outside_the_sheet_folder(tmp_path):
    s, root = make_run(tmp_path)
    out = tmp_path / 'scratch' / 'sheets'
    key = sheets.build(s, [root], 2, out)
    key_file = out.with_name('sheets.key.json')
    assert key_file.is_file() and json.loads(key_file.read_text()) == key
    assert not any(p.name.endswith('key.json') for p in out.rglob('*'))
    entry = next(iter(key.values()))
    assert set(entry) == {'case', 'arm', 'model', 'run', 'rep'} and entry['run'] == RUN_ID
    assert {(v['arm'], v['model'], v['rep']) for v in key.values()} == {
        (arm, model, n) for arm in (ARM_A, ARM_B) for model in (OPUS, SONNET) for n in range(1, NO_REPS + 1)}


def test_grades_file_starts_with_the_reader_line(tmp_path):
    s, root = make_run(tmp_path)
    out = tmp_path / 'sheets'
    sheets.build(s, [root], 2, out)
    assert (out / 'grades.tsv').read_text().splitlines() == ['# reader: <name>; saw before: no']


def test_void_reps_are_left_out(tmp_path):
    s, root = make_run(tmp_path, void_rep=(ARM_A, OPUS, 2))
    out = tmp_path / 'sheets'
    key = sheets.build(s, [root], 2, out)
    assert len(key) == 4 * NO_REPS - 1
    assert (ARM_A, OPUS, 2) not in {(v['arm'], v['model'], v['rep']) for v in key.values()}
    assert (out / 'K1.txt').read_text().count('\n--- ') == 4 * NO_REPS - 1


def test_a_void_mark_in_results_alone_leaves_the_rep_out(tmp_path):
    s, root = make_run(tmp_path)
    results = json.loads((root / 'results.json').read_text())
    results['reps'][0]['void'] = ['SESSION']
    (root / 'results.json').write_text(json.dumps(results))
    key = sheets.build(s, [root], 2, tmp_path / 'sheets')
    assert len(key) == 4 * NO_REPS - 1


def test_a_void_mark_in_the_kept_file_alone_leaves_the_rep_out(tmp_path):
    s, root = make_run(tmp_path)
    kept = root / 'K1' / ARM_B / SONNET / 'rep1.json'
    kept.write_text(json.dumps({'result': 'x', 'void': ['SESSION']}))
    key = sheets.build(s, [root], 2, tmp_path / 'sheets')
    assert len(key) == 4 * NO_REPS - 1


def test_filters_pick_arm_model_and_case(tmp_path):
    s, root = make_run(tmp_path)
    key = sheets.build(s, [root], 2, tmp_path / 'a', arms=[ARM_A], models=[SONNET], cases=['K1'])
    assert {(v['arm'], v['model']) for v in key.values()} == {(ARM_A, SONNET)}
    with pytest.raises(sheets.SheetError, match='no replies'):
        sheets.build(s, [root], 2, tmp_path / 'b', cases=['K9'])


def test_two_runs_share_one_shuffled_list_with_unique_labels(tmp_path):
    s, root = make_run(tmp_path)
    second = tmp_path / 'runs' / 'round1' / 'run8'
    for path in root.rglob('rep*.json'):
        target = second / path.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(path.read_text())
    (second / 'results.json').write_text((root / 'results.json').read_text().replace(RUN_ID, 'run8'))
    key = sheets.build(s, [root, second], 4, tmp_path / 'sheets')
    assert len(key) == 8 * NO_REPS and {v['run'] for v in key.values()} == {RUN_ID, 'run8'}
    assert (tmp_path / 'sheets' / 'K1.txt').read_text().count('\n--- ') == 8 * NO_REPS


def test_labels_are_unique_across_cases(tmp_path, monkeypatch):
    s, root = make_run(tmp_path)
    case_dir = s.dir / 'cases'
    (case_dir / 'K2').mkdir()
    for name in ('conversation.txt', 'rule.txt'):
        (case_dir / 'K2' / name).write_text((case_dir / 'K1' / name).read_text())
    toml = s.dir / 'suite.toml'
    toml.write_text(toml.read_text() + "\n[[case]]\nid = 'K2'\nreads = []\nbar = { pass = 4, of = 5, "
                    "non_regression = false }\ngraders = ['hand']\n")
    s = suite.load(s.dir)
    for path in list(root.glob('K1/*/*/rep*.json')):
        target = root / 'K2' / path.relative_to(root / 'K1')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(path.read_text())
    results = json.loads((root / 'results.json').read_text())
    results['reps'] += [{**entry, 'case': 'K2'} for entry in results['reps']]
    (root / 'results.json').write_text(json.dumps(results))
    key = sheets.build(s, [root], 4, tmp_path / 'sheets')
    assert len(key) == 8 * NO_REPS and {v['case'] for v in key.values()} == {'K1', 'K2'}


def test_a_label_clash_is_redrawn(tmp_path, monkeypatch):
    s, root = make_run(tmp_path, reps=5)
    draws = iter([1, 1, 1, 2, 2, 3] + list(range(10, 200)))
    monkeypatch.setattr(sheets, '_draw', lambda rng: next(draws))
    key = sheets.build(s, [root], 4, tmp_path / 'sheets')
    assert len(key) == 20 and {'000001', '000002', '000003'} <= set(key)


def test_cli_sheets_writes_to_scratch_and_prints_the_folder(tmp_path, monkeypatch, capsys):
    s, root = make_run(tmp_path)
    scratch = tmp_path / 'scratch'
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(scratch))
    (s.dir / 'registration.json').write_text(json.dumps({'records': [{'round': 1, 'suite_hash': 'x'}]}))
    code = cli.main(['sheets', str(s.dir), '--run', str(root), '--seed', '9', '--arm', ARM_A])
    out = scratch / 'demo' / 'sheets' / 'round1-s9'
    assert code == 0 and capsys.readouterr().out.strip() == str(out)
    assert (out / 'K1.txt').is_file() and out.with_name('round1-s9.key.json').is_file()
    key = json.loads(out.with_name('round1-s9.key.json').read_text())
    assert {v['arm'] for v in key.values()} == {ARM_A} and len(key) == 2 * NO_REPS
    assert cli.main(['sheets', str(s.dir), '--run', str(root), '--seed', '9']) == 2
    assert 'exists' in capsys.readouterr().err


def test_cli_sheets_takes_the_round_from_the_run_dir_without_a_record(tmp_path, monkeypatch, capsys):
    s, root = make_run(tmp_path, round_dir='round3')
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(tmp_path / 'scratch'))
    assert cli.main(['sheets', str(s.dir), '--run', str(root), '--seed', '1']) == 0
    assert capsys.readouterr().out.strip().endswith('round3-s1')


def test_cli_sheets_refuses_an_unknown_arm_and_a_missing_run(tmp_path, monkeypatch, capsys):
    s, root = make_run(tmp_path)
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(tmp_path / 'scratch'))
    assert cli.main(['sheets', str(s.dir), '--run', str(root), '--seed', '1', '--arm', 'nope']) == 2
    assert 'no arm nope' in capsys.readouterr().err
    assert cli.main(['sheets', str(s.dir), '--run', str(tmp_path / 'missing'), '--seed', '1']) == 2
    assert 'refused' in capsys.readouterr().err


def test_cli_sheets_names_the_folder_after_the_runs_round_not_the_newest_record(tmp_path, monkeypatch, capsys):
    s, root = make_run(tmp_path)
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(tmp_path / 'scratch'))
    (s.dir / 'registration.json').write_text(json.dumps({'records': [{'round': 1}, {'round': 2}]}))
    assert cli.main(['sheets', str(s.dir), '--run', str(root), '--seed', '4']) == 0
    assert capsys.readouterr().out.strip().endswith('round1-s4')


def test_cli_sheets_refuses_runs_from_two_rounds(tmp_path, monkeypatch, capsys):
    s, root = make_run(tmp_path)
    other = tmp_path / 'other'
    other.mkdir()
    _, second = make_run(other, run_id='run2', round_dir='round2')
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(tmp_path / 'scratch'))
    assert cli.main(['sheets', str(s.dir), '--run', str(root), '--run', str(second), '--seed', '4']) == 2
    err = capsys.readouterr().err
    assert err.count('\n') == 1 and 'round' in err
    assert not (tmp_path / 'scratch' / 'demo' / 'sheets').exists()


def test_cli_sheets_takes_the_round_from_the_stamp_before_the_dir_name(tmp_path, monkeypatch, capsys):
    s, root = make_run(tmp_path, round_dir='round1')
    results = json.loads((root / 'results.json').read_text())
    results['stamp']['round'] = 2
    (root / 'results.json').write_text(json.dumps(results))
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(tmp_path / 'scratch'))
    assert cli.main(['sheets', str(s.dir), '--run', str(root), '--seed', '4']) == 0
    assert capsys.readouterr().out.strip().endswith('round2-s4')
