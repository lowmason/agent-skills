'''Tests for notice.py: the notice's line for each outcome (drift spec R9.4,
R12.2's R9 bullet) and the files check --hook leaves for notice.sh.'''
import hashlib
import json
import re
from datetime import date, datetime, timedelta, timezone

import notice

NOW = datetime(2026, 10, 17, 9, 0, tzinfo=timezone.utc)
EPOCH = int(NOW.timestamp())
TODAY = date(2026, 10, 17)


def report(lint=0, ahead=0, reference='2.1.345', due_from='2027-01-09', move_due=False, changelog=None,
           advances=0, guards=()):
    '''A report holding what due_message reads: `due` and `advances`.'''
    due = {'lint': lint, 'changelog': changelog, 'guards': list(guards), 'unsettled_guards': [],
           'move': {'reference': reference, 'ahead': ahead, 'due_from': due_from, 'due': move_due}}
    return {'due': due, 'advances': [{'release': '2.1.346', 'item': f'i{n}', 'artifact': 'a', 'line': 'l'}
                                     for n in range(advances)],
            'errors': []}


def guard(version='2.1.350'):
    return {'version': version, 'path': '~/.local/bin/claude', 'probes': ['guard-liveness']}


def batch(releases=2, due=True):
    return {'releases': releases, 'oldest': '2.1.901', 'last_triage': '2026-10-10', 'due': due}


def test_the_notice_states_the_distance_the_cap_advances_and_guards():
    msg = notice.due_message(report(ahead=3, advances=2, guards=[guard()]), TODAY)
    assert msg == ('cc-guide · 3 releases past 2.1.345 (cap 2027-01-09) · 2 ADVANCES waiting · '
                   'guard probes due on 2.1.350 → /cc-guide')


def test_the_notice_leaves_out_docs_blocks_and_audits():
    got = notice.due_message(dict(report(ahead=1), findings={'alpha': [{'kind': 'changed', 'candidates': ['a.b']}]},
                                  at_move={'audit': 'hooks', 'blocks': 4, 'probes': [{'probe': 'p'}]}), TODAY)
    assert got == 'cc-guide · 1 release past 2.1.345 (cap 2027-01-09) → /cc-guide'


def test_the_notice_is_none_at_the_reference_release_with_nothing_waiting():
    assert notice.due_message(report(), TODAY) is None


def test_lint_comes_first_and_each_part_stands_alone():
    assert notice.due_message(report(lint=1), TODAY) == 'cc-guide · 1 lint violation → /cc-guide'
    assert notice.due_message(report(lint=2), TODAY) == 'cc-guide · 2 lint violations → /cc-guide'
    assert notice.due_message(report(advances=1), TODAY) == 'cc-guide · 1 ADVANCES waiting → /cc-guide'
    assert notice.due_message(report(guards=[guard()]), TODAY) == (
        'cc-guide · guard probes due on 2.1.350 → /cc-guide')


def test_a_move_due_is_said_inside_the_brackets_and_a_move_not_due_is_not():
    due = notice.due_message(report(ahead=1, move_due=True), TODAY)
    assert due == 'cc-guide · 1 release past 2.1.345 (cap 2027-01-09, move due) → /cc-guide'
    assert ', move due' not in notice.due_message(report(ahead=1), TODAY)


def test_the_triage_part_names_its_releases_and_a_batch_not_due_is_left_out():
    assert notice.due_message(report(changelog=batch(1)), TODAY) == 'cc-guide · triage due: 1 release → /cc-guide'
    assert notice.due_message(report(changelog=batch(4)), TODAY) == 'cc-guide · triage due: 4 releases → /cc-guide'
    assert notice.due_message(report(changelog=batch(4, due=False)), TODAY) is None


def test_every_part_together_in_the_stated_order_with_several_guards():
    got = notice.due_message(report(lint=1, ahead=2, move_due=True, changelog=batch(5), advances=3,
                                    guards=[guard('2.1.350'), guard('2.1.351')]), TODAY)
    assert got == ('cc-guide · 1 lint violation · 2 releases past 2.1.345 (cap 2027-01-09, move due) · '
                   'triage due: 5 releases · 3 ADVANCES waiting · guard probes due on 2.1.350 · '
                   'guard probes due on 2.1.351 → /cc-guide')


def test_a_line_with_many_guards_stays_under_the_limit():
    guards = [guard(f'2.1.{n}') for n in range(300, 330)]
    got = notice.due_message(report(lint=1, ahead=2, move_due=True, changelog=batch(5), advances=3,
                                    guards=guards), TODAY)
    assert len(got) < notice.LIMIT
    assert got.endswith(' more guard versions → /cc-guide')
    assert 'guard probes due on 2.1.300 ·' in got


def test_a_line_exactly_at_the_limit_keeps_its_guard():
    base = 'cc-guide · guard probes due on 2.1.350 → /cc-guide'
    assert notice.due_message(report(guards=[guard()]), TODAY, limit=len(base) + 1) == base
    short = 'cc-guide · guard probes due on 2.1.350 · +1 more guard versions → /cc-guide'
    two = [guard(), guard('2.1.351')]
    assert notice.due_message(report(guards=two), TODAY, limit=len(short) + 1) == short
    assert notice.due_message(report(guards=two), TODAY, limit=len(short)) == (
        'cc-guide · +2 more guard versions → /cc-guide')


def test_the_error_line_names_the_reason_and_the_age_of_the_last_good_check():
    assert notice.error_message('https://example.invalid/changelog.md: timed out',
                                EPOCH - 3 * notice.DAY - 5, EPOCH) == (
        'cc-guide · check failed: https://example.invalid/changelog.md: timed out · '
        'last good check 3 d ago → uv run python build/cc_guide/cli.py check')
    assert notice.error_message('boom', None, EPOCH) == (
        'cc-guide · check failed: boom · no good check yet → uv run python build/cc_guide/cli.py check')


def test_a_long_reason_is_cut_to_keep_the_line_under_the_limit():
    assert notice.LIMIT == 300   # R9.4: "under 300 characters"
    got = notice.error_message('x' * 1000 + '\nsecond line', None, EPOCH)
    assert len(got) == notice.LIMIT - 1
    assert '\n' not in got
    assert '… · no good check yet' in got


def test_the_notice_is_one_ascii_json_line_written_before_its_digest(tmp_path, monkeypatch):
    order = []
    real = notice.os.replace

    def replace(src, dst):
        order.append(dst.name)
        real(src, dst)
    monkeypatch.setattr(notice.os, 'replace', replace)
    notice.write_notice(tmp_path, 'cc-guide · x → /cc-guide')
    text = (tmp_path / notice.NOTICE).read_text(encoding='utf-8')
    assert text.isascii() and text.count('\n') == 1
    assert json.loads(text) == notice.payload('cc-guide · x → /cc-guide')
    assert (tmp_path / notice.DIGEST).read_text() == hashlib.sha256(text.encode()).hexdigest() + '\n'
    assert order == [notice.NOTICE, notice.DIGEST]
    assert sorted(p.name for p in tmp_path.iterdir()) == [notice.DIGEST, notice.NOTICE]


def test_nothing_due_writes_an_empty_notice(tmp_path):
    notice.write_notice(tmp_path, None)
    assert (tmp_path / notice.NOTICE).read_text() == ''
    assert (tmp_path / notice.DIGEST).read_text() == hashlib.sha256(b'').hexdigest() + '\n'


def test_a_good_check_records_itself_and_a_failed_one_keeps_the_last_good_check(tmp_path):
    first = notice.record_check(tmp_path, 1, NOW, 'r1')
    assert (first['run'], first['exit'], first['ok_epoch']) == ('r1', 1, EPOCH)
    failed = notice.record_check(tmp_path, 2, NOW + timedelta(hours=30), 'r2')
    assert (failed['run'], failed['exit'], failed['ok_at'], failed['ok_epoch']) == ('r2', 2, first['ok_at'], EPOCH)
    assert json.loads((tmp_path / notice.LAST_CHECK).read_text()) == failed
    assert notice.last_ok(tmp_path) == EPOCH


def test_a_first_failure_records_no_good_check(tmp_path):
    record = notice.record_check(tmp_path, 2, NOW, None)
    assert (record['ok_at'], record['ok_epoch'], notice.last_ok(tmp_path)) == (None, None, None)


def test_the_record_keeps_the_two_lines_notice_sh_reads(tmp_path):
    '''notice.sh reads last-check.json with sed and grep, not a JSON parser:
    ok_epoch alone on its line, and the run ID as "run": "<id>".'''
    notice.record_check(tmp_path, 0, NOW, '123.456')
    text = (tmp_path / notice.LAST_CHECK).read_text()
    assert re.search(rf'^ *"ok_epoch": {EPOCH},?$', text, re.M)
    assert '"run": "123.456"' in text


def test_after_check_writes_the_notice_for_each_exit_then_the_record(tmp_path):
    due = report(changelog={'releases': 2, 'oldest': '2.1.901', 'last_triage': '2026-10-10', 'due': True})
    notice.after_check(tmp_path, 1, due, NOW, TODAY, 'r1')
    assert json.loads((tmp_path / notice.NOTICE).read_text())['systemMessage'] == (
        'cc-guide · triage due: 2 releases → /cc-guide')
    notice.after_check(tmp_path, 0, report(), NOW, TODAY, 'r2')
    assert (tmp_path / notice.NOTICE).read_text() == ''
    failing = dict(report(), errors=['https://example.invalid/llms.txt: HTTP 503'])
    notice.after_check(tmp_path, 2, failing, NOW + timedelta(days=2), date(2026, 10, 19), 'r3')
    assert json.loads((tmp_path / notice.NOTICE).read_text())['systemMessage'] == (
        'cc-guide · check failed: https://example.invalid/llms.txt: HTTP 503 · '
        'last good check 2 d ago → uv run python build/cc_guide/cli.py check')
    assert notice.read_last_check(tmp_path)['run'] == 'r3'


def line_in(cache):
    return json.loads((cache / notice.NOTICE).read_text())['systemMessage']


def test_after_check_writes_a_notice_for_exit_zero_and_one_but_none_for_nothing_due(tmp_path):
    notice.after_check(tmp_path, 0, report(ahead=2), NOW, TODAY, 'r1')
    assert line_in(tmp_path) == 'cc-guide · 2 releases past 2.1.345 (cap 2027-01-09) → /cc-guide'
    notice.after_check(tmp_path, 1, report(ahead=2, move_due=True), NOW, TODAY, 'r2')
    assert line_in(tmp_path) == 'cc-guide · 2 releases past 2.1.345 (cap 2027-01-09, move due) → /cc-guide'
    notice.after_check(tmp_path, 0, report(), NOW, TODAY, 'r3')
    assert (tmp_path / notice.NOTICE).read_text() == ''


def test_an_exit_two_leaves_the_error_line_whatever_the_report_holds(tmp_path):
    notice.after_check(tmp_path, 2, dict(report(ahead=2), errors=['x' * 1000]), NOW, TODAY, 'r4')
    got = line_in(tmp_path)
    assert got.startswith('cc-guide · check failed: ') and len(got) < notice.LIMIT
    assert got.endswith(' → uv run python build/cc_guide/cli.py check')


def test_after_failure_writes_the_error_line_and_records_an_exit_two(tmp_path):
    notice.after_failure(tmp_path, 'RuntimeError: boom', NOW, 'r9')
    assert json.loads((tmp_path / notice.NOTICE).read_text())['systemMessage'] == (
        'cc-guide · check failed: RuntimeError: boom · no good check yet'
        ' → uv run python build/cc_guide/cli.py check')
    record = notice.read_last_check(tmp_path)
    assert (record['run'], record['exit']) == ('r9', 2)


NOTE = ('The line above is the Claude Code drift notice for this repository. The repository owner wants the first '
        'reply of this session to quote it, because the Desktop app does not display hook messages.')


def test_the_payload_shows_the_line_and_gives_claude_the_line_and_the_note():
    assert notice.payload('cc-guide · x → /cc-guide') == {
        'systemMessage': 'cc-guide · x → /cc-guide',
        'hookSpecificOutput': {'hookEventName': 'SessionStart',
                               'additionalContext': 'cc-guide · x → /cc-guide\n' + NOTE}}
    assert NOTE.isascii() and '"' not in NOTE and '\\' not in NOTE
