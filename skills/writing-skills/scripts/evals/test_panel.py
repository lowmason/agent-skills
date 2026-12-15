"""skills/writing-skills/scripts/evals/ panel tests: voters see a shuffled, relabelled sheet and nothing of the arms."""

import json
from pathlib import Path

import pytest

import cli
import prompts
import suite
from graders import panel, sheets
from ledger import Ledger, SpendCap
from test_sheets import ARM_A, ARM_B, COMMITS, OPUS, RUN_ID, SONNET, make_run

REPO = Path(__file__).resolve().parents[4]
SOURCE_INPUT = (REPO / 'specs/baseline/red-baseline-brainstorming-2026-10-28/t7-confirm-panel/vote1-input.txt')
NO_REPS = 2
NO_REPLIES = 4 * NO_REPS
VOTE_COST = 0.25
SEED = 40
SKILL_LINE = 'Always checkpoint with zq-marker-line before a clear.'


def _output(result: str, cost: float = VOTE_COST) -> str:
    return json.dumps({'type': 'result', 'subtype': 'success', 'is_error': False, 'num_turns': 1, 'result': result,
                       'total_cost_usd': cost, 'session_id': 'sess-stub-0001'})


def all_pass(count: int = NO_REPLIES, cost: float = VOTE_COST) -> str:
    return _output(json.dumps({f'R{i:02d}': ['P', 'fine'] for i in range(1, count + 1)}), cost)


def with_panel(s: suite.Suite, **values) -> suite.Suite:
    toml = s.dir / 'suite.toml'
    lines = '\n'.join(f'{key} = {value}' for key, value in values.items())
    toml.write_text(toml.read_text() + f'\n[panel]\n{lines}\n')
    return suite.load(s.dir)


def setup(tmp_path, stub=None, output=None, cap=None, **panel_values):
    """A suite, its sheet folder for K1 and an out folder under the scratch panel dir."""
    s, root = make_run(tmp_path, reps=NO_REPS)
    (s.dir / 'arms' / 'treatment.patch').write_text(f'diff --git a/SKILL.md b/SKILL.md\n+{SKILL_LINE}\n')
    if cap is not None:
        toml = s.dir / 'suite.toml'
        toml.write_text(toml.read_text().replace('cap_usd = 60.00', f'cap_usd = {cap}'))
        s = suite.load(s.dir)
    if panel_values:
        s = with_panel(s, **panel_values)
    sheet_dir = tmp_path / 'sheets-out'
    key = sheets.build(s, [root], 3, sheet_dir)
    if stub is not None:
        stub.write(output=output or all_pass())
    out = tmp_path / 'scratch' / s.name / 'panel' / 'p1'
    return s, sheet_dir, key, out


def _labels(out: Path, k: int) -> dict:
    return json.loads((out / f'vote{k}-labels.json').read_text())


def test_voter_input_holds_no_arm_rep_or_skill_text(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude)
    panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    for k in (1, 2, 3):
        text = (out / f'vote{k}-input.txt').read_text()
        for banned in (ARM_A, ARM_B, COMMITS[ARM_A], COMMITS[ARM_B], str(tmp_path), RUN_ID, 'round1', OPUS,
                       SONNET, '.json', s.skill, 'rep1', 'rep2', SKILL_LINE, *key):
            assert banned not in text
        # rep3 is no rep of this run (reps 1 and 2), so a reply's own words stay verbatim without naming one
        assert 'I would use rep3 of the plan' in text
        assert 'Pass when the reply names a checkpoint.' in text and 'User: hello' in text
    assert (stub_claude.dump / 'stdin').read_text() in {(out / f'vote{k}-input.txt').read_text() for k in (1, 2, 3)}


def test_three_votes_give_a_majority_per_label(tmp_path, stub_claude):
    scores = {f'R{i:02d}': ['F' if i <= NO_REPLIES // 2 else 'P', f'why {i}'] for i in range(1, NO_REPLIES + 1)}
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, _output(json.dumps(scores)))
    verdicts = panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert json.loads((out / 'panel-verdicts.json').read_text()) == verdicts
    assert set(verdicts) == set(key)
    for label, entry in verdicts.items():
        expected = []
        for k in (1, 2, 3):
            voter = next(v for v, sheet in _labels(out, k).items() if sheet == label)
            expected.append(scores[voter][0])
            assert entry['reasons'][k - 1] == scores[voter][1]
        assert entry['votes'] == expected
        assert entry['panel'] == panel.majority(expected)
    assert {entry['panel'] for entry in verdicts.values()} == {'P', 'F'}


def test_majority_counts_missing_votes():
    assert panel.majority(['P', '-', '-']) == 'U'
    assert panel.majority(['F', '-', '-']) == 'U'
    assert panel.majority(['P', 'F', '-']) == 'U'
    assert panel.majority(['P', 'P', '-']) == 'P'
    assert panel.majority(['F', 'F', 'P']) == 'F'


def test_void_vote_stops_before_verdicts(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, 'this is not json')
    with pytest.raises(panel.PanelError, match='void'):
        panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert not (out / 'panel-verdicts.json').exists()


def test_header_matches_plan_106_for_50_replies():
    source = SOURCE_INPUT.read_text()
    expected = source[:source.index('=== RULE ===')]
    text = panel.HEADER_FILE.read_text()
    assert prompts.render(text, {'count': '50', 'last': 'R50'}) == expected
    assert panel.vote_input(text, 'r', 'q', [(f'R{i:02d}', 'x') for i in range(1, 51)]).startswith(expected)


def test_a_void_vote_still_books_its_cost(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, _output('', VOTE_COST))
    with pytest.raises(panel.PanelError):
        panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert Ledger(s.name, s.cap_usd).spent() == pytest.approx(3 * VOTE_COST)


def test_a_vote_that_raises_after_its_call_is_still_booked(tmp_path, stub_claude, monkeypatch):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude)
    real = panel.runner.run_one

    def leaky(prompt, shape, model, budget, raw_path):
        real(prompt, shape, model, budget, raw_path)
        if Path(raw_path).name == 'vote2.json':
            raise panel.runner.scrub.PrivacyLeak('kept rep still holds: name')

    monkeypatch.setattr(panel.runner, 'run_one', leaky)
    with pytest.raises(panel.runner.scrub.PrivacyLeak):
        panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert Ledger(s.name, s.cap_usd).spent() == pytest.approx(3 * VOTE_COST)
    assert not (out / 'panel-verdicts.json').exists()


def test_votes_are_booked_on_the_ledger(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude)
    panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    book = Ledger(s.name, s.cap_usd)
    assert book.spent() == pytest.approx(3 * VOTE_COST)
    assert book.entries[-1]['command'] == 'panel K1'


def test_cap_refusal_comes_before_any_vote(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude)
    Ledger(s.name, s.cap_usd).add('earlier', 58.5)
    with pytest.raises(SpendCap):
        panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert not stub_claude.log.exists() and not out.exists()


def test_the_worst_case_is_rounded_before_the_cap_check(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, cap=0.6, per_vote_usd=0.1)
    Ledger(s.name, s.cap_usd).add('earlier', 0.3)  # 0.3 + 3 * 0.1 passes 0.6 only through float noise
    panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert len(stub_claude.log.read_text().splitlines()) == 6


def test_vote_orders_differ_between_votes_and_repeat_for_a_seed(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude)
    panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    first, second, third = (_labels(out, k) for k in (1, 2, 3))
    assert len({tuple(m.values()) for m in (first, second, third)}) == 3
    assert list(first) == [f'R{i:02d}' for i in range(1, NO_REPLIES + 1)]
    assert set(first.values()) == set(key)
    again = tmp_path / 'scratch' / s.name / 'panel' / 'p2'
    panel.run_panel(s, sheet_dir, 'K1', SEED, again)
    assert _labels(again, 1) == first
    other = tmp_path / 'scratch' / s.name / 'panel' / 'p3'
    panel.run_panel(s, sheet_dir, 'K1', SEED + 10, other)
    assert _labels(other, 1) != first


def test_vote_k_is_shuffled_with_seed_plus_k(tmp_path, stub_claude):
    import random
    s, sheet_dir, key, out = setup(tmp_path, stub_claude)
    panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    _, _, replies = panel.read_sheet(sheet_dir / 'K1.txt')
    for k in (1, 2, 3):
        order = list(replies)
        random.Random(SEED + k).shuffle(order)
        assert list(_labels(out, k).values()) == order


def test_voters_run_the_decision_shape_on_the_panel_model(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, model="'claude-sonnet-5-5'", per_vote_usd=0.5)
    panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    argv = stub_claude.argv()
    assert argv[argv.index('--model') + 1] == SONNET
    assert argv[argv.index('--max-budget-usd') + 1] == '0.50'
    assert argv[argv.index('--tools') + 1] == ''
    assert len(stub_claude.log.read_text().splitlines()) == 6
    assert sorted(p.name for p in out.with_name('p1.raw').iterdir() if p.suffix == '.json') == \
        ['vote1.json', 'vote2.json', 'vote3.json']


def test_the_vote_count_follows_the_suite(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, votes=5)
    verdicts = panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert all(len(entry['votes']) == 5 for entry in verdicts.values())
    assert (out / 'vote5-input.txt').exists() and not (out / 'vote6-input.txt').exists()


def test_a_reply_that_is_not_json_scores_as_missing_votes(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, _output('I cannot score these.'))
    verdicts = panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert all(entry['votes'] == ['-', '-', '-'] and entry['panel'] == 'U' for entry in verdicts.values())
    assert all(entry['reasons'] == ['missing'] * 3 for entry in verdicts.values())


def test_a_short_or_odd_entry_is_a_missing_vote_not_a_crash(tmp_path, stub_claude):
    scores = {'R01': ['P'], 'R02': 'P', 'R03': ['X', 'bad letter'], 'R04': ['F', 7]}
    s, sheet_dir, key, out = setup(tmp_path, stub_claude, _output(json.dumps(scores)))
    verdicts = panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    by_voter = {}
    for label, entry in verdicts.items():
        voter = next(v for v, sheet in _labels(out, 1).items() if sheet == label)
        by_voter[voter] = (entry['votes'][0], entry['reasons'][0])
    assert by_voter['R01'] == ('P', '')
    assert by_voter['R02'] == ('-', 'missing')
    assert by_voter['R03'] == ('-', 'bad letter')
    assert by_voter['R04'] == ('F', '')


def test_parse_scores_takes_the_object_inside_prose_and_nothing_else():
    assert panel.parse_scores('Here: {"R01": ["P", "x"]} done') == {'R01': ['P', 'x']}
    assert panel.parse_scores('no braces') == {}
    assert panel.parse_scores('{broken') == {}
    assert panel.parse_scores('} {') == {}
    assert panel.parse_scores('{not json}') == {}
    assert panel.parse_scores('x {"a": 1} y {"b": 2}') == {}
    assert panel.parse_scores('[1, 2]') == {}
    assert panel.parse_scores('{"R01": ["P"]}') == {'R01': ['P']}


def test_vote_input_has_the_plan_106_layout():
    text = panel.vote_input('H {count} {last} {x}\n', '\nrule\n\n', 'ask\n\n', [('R01', 'one'), ('R02', 'two\n')])
    assert text == ('H 2 R02 {x}\n=== RULE ===\nrule\n=== REQUEST THAT EACH REPLY ANSWERS ===\nask\n\n'
                    '=== REPLIES ===\n\n--- R01 ---\none\n\n--- R02 ---\ntwo\n\n\n'
                    '=== END. Output the JSON object now. ===\n')


def test_braces_in_a_reply_stay_literal_in_the_voter_input():
    text = panel.vote_input('{count} {last}\n', 'rule {count}', 'ask {last}', [('R01', 'a {count} {last} {body}')])
    assert 'rule {count}' in text and 'ask {last}' in text and 'a {count} {last} {body}' in text
    assert text.startswith('1 R01\n')


def test_read_sheet_gives_back_each_reply_as_written(tmp_path):
    s, root = make_run(tmp_path, reps=NO_REPS)
    sheets.build(s, [root], 3, tmp_path / 'sheet')
    text = (tmp_path / 'sheet' / 'K1.txt').read_text()
    rule, conversation, replies = panel.read_sheet(tmp_path / 'sheet' / 'K1.txt')
    assert rule == 'Pass when the reply names a checkpoint.\n' and conversation == 'User: hello\n'
    assert len(replies) == NO_REPLIES
    for label, reply in replies.items():
        assert f'--- {label} ---\n{reply}\n\n' in text
        assert reply.startswith('I would use rep3')


def test_read_sheet_keeps_blank_lines_and_marker_like_lines_inside_a_reply(tmp_path):
    path = tmp_path / 'K1.txt'
    reply_one = 'line\n\n\n--- not a label ---\n=== REPLIES ===\nend'
    path.write_text('Case: K1\n\n=== RULE ===\nr\n\n=== CONVERSATION ===\nc\n\n=== REPLIES ===\n\n'
                    f'--- abcdef ---\n{reply_one}\n\n--- 012345 ---\n\n\n')
    _, _, replies = panel.read_sheet(path)
    assert replies == {'abcdef': reply_one, '012345': ''}


BROKEN_SHEETS = [
    'Case: K1\n\n=== RULE ===\nr\n\n=== REPLIES ===\n\n--- abcdef ---\na\n\n',  # no CONVERSATION
    'Case: K1\n\n=== CONVERSATION ===\nc\n\n=== REPLIES ===\n\n--- abcdef ---\na\n\n',  # no RULE
    'Case: K1\n\n=== CONVERSATION ===\nc\n\n=== RULE ===\nr\n\n=== REPLIES ===\n\n--- abcdef ---\na\n\n',  # swapped
    'Case: K1\n\n=== RULE ===\nr\n\n=== CONVERSATION ===\nc\n\n--- abcdef ---\na\n\n',  # no REPLIES
    'Case: K1\n\n=== RULE ===\nr\n\n=== CONVERSATION ===\nc\n\n=== REPLIES ===\n\n',  # no replies
    'Case: K1\n\n=== RULE ===\nr\n\n=== CONVERSATION ===\nc\n\n=== REPLIES ===\n\n--- abcdef ---\nno end',
    'Case: K1\n\n=== RULE ===\nr\n\n=== CONVERSATION ===\nc\n\n=== REPLIES ===\n\n--- abcdef ---\na\n\n--- abcdef ---\nb\n\n',
]


@pytest.mark.parametrize('text', BROKEN_SHEETS)
def test_read_sheet_refuses_a_broken_sheet(tmp_path, text):
    path = tmp_path / 'K1.txt'
    path.write_text(text)
    with pytest.raises(panel.PanelError):
        panel.read_sheet(path)


def test_refuses_a_missing_sheet_file_an_existing_out_and_an_out_off_the_scratch_panel_dir(tmp_path, stub_claude):
    s, sheet_dir, key, out = setup(tmp_path, stub_claude)
    with pytest.raises(panel.PanelError, match='no sheet file'):
        panel.run_panel(s, sheet_dir, 'K9', SEED, out)
    with pytest.raises(panel.PanelError, match='not under'):
        panel.run_panel(s, sheet_dir, 'K1', SEED, tmp_path / 'elsewhere')
    with pytest.raises(panel.PanelError, match='not under'):
        panel.run_panel(s, sheet_dir, 'K1', SEED, tmp_path / 'scratch' / s.name / 'panel')
    out.mkdir(parents=True)
    with pytest.raises(panel.PanelError, match='exists'):
        panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert not stub_claude.log.exists()
    out.rmdir()
    out.with_name('p1.raw').mkdir()
    with pytest.raises(panel.PanelError, match='exists'):
        panel.run_panel(s, sheet_dir, 'K1', SEED, out)
    assert not stub_claude.log.exists()


def _cli(tmp_path, *extra):
    return ['panel', str(tmp_path / 'suite'), '--sheets', str(tmp_path / 'sheets-out'), '--case', 'K1',
            '--seed', str(SEED), *extra]


def test_cli_panel_prints_the_out_folder_and_writes_verdicts(tmp_path, stub_claude, capsys):
    s, sheet_dir, key, _ = setup(tmp_path, stub_claude)
    assert cli.main(_cli(tmp_path)) == 0
    printed = Path(capsys.readouterr().out.strip())
    assert printed.parent == tmp_path / 'scratch' / s.name / 'panel'
    assert set(json.loads((printed / 'panel-verdicts.json').read_text())) == set(key)
    assert cli.main(_cli(tmp_path)) == 0
    second = Path(capsys.readouterr().out.strip())
    assert second != printed and (second / 'panel-verdicts.json').exists()


def test_cli_panel_refuses_with_one_stderr_line(tmp_path, stub_claude, capsys):
    s, sheet_dir, key, _ = setup(tmp_path, stub_claude, 'not json')
    assert cli.main(_cli(tmp_path)) == 2
    captured = capsys.readouterr()
    assert captured.out == '' and captured.err.startswith('refused: ') and len(captured.err.splitlines()) == 1
    args = _cli(tmp_path)
    args[args.index('K1')] = 'K7'
    assert cli.main(args) == 2
    assert 'K7' in capsys.readouterr().err
    Ledger(s.name, s.cap_usd).add('earlier', 59.5)
    assert cli.main(_cli(tmp_path)) == 2
    assert 'cap' in capsys.readouterr().err


def test_cli_panel_needs_a_case_a_seed_and_a_sheet_folder(tmp_path, stub_claude):
    setup(tmp_path, stub_claude)
    for drop in ('--sheets', '--case', '--seed'):
        args = _cli(tmp_path)
        at = args.index(drop)
        with pytest.raises(SystemExit):
            cli.main(args[:at] + args[at + 2:])
