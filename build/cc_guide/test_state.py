'''Tests for state.py: the manifest, the baseline, PROBES.md, the repo
source and the cache layout (drift spec R2, R6.1).'''
import json
import shutil
import subprocess
import tomllib
from datetime import date

import pytest

import blocks
import guide
import state
from cc_fixtures import (MANIFEST_TOML, MARKDOWN_PAGE, MDX_PAGE, docs_dir, fixture_repo, fixture_snapshot,  # noqa: F401
                         fixture_state, git, guide_text, isolated_home, write_tree)

STAMP = {'release': '2.1.900', 'date': '2026-09-02'}
SECTION = {'checked': STAMP, 'changed': '2.1.900', 'audited': STAMP, 'text_hash': 'sha256:' + 'a' * 64}


def baseline_text(**changes):
    raw = {'format': 4, 'reference': STAMP, 'triaged': STAMP, 'pending': [], 'advances': [],
           'sections': {'alpha.overview': dict(SECTION)},
           'groups': {'alpha': {'blocks': {'tools': {'1' * 16: '0' * 16}}, 'snapshot': {'tools': '2.1.900'}}},
           'llms': ['tools'], 'cited': {}}
    raw.update(changes)
    return json.dumps(raw)


def test_the_fixture_manifest_parses_in_manifest_order():
    m = state.parse_manifest(MANIFEST_TOML)
    assert list(m.groups) == ['alpha', 'beta']
    assert m.groups['beta'] == state.Group(['beta.overview', 'beta.reference'],
                                           {'events': 'all', 'env-vars': 'terms', 'platform:pricing': 'terms'})
    assert m.pages() == ['tools', 'env-vars', 'events', 'platform:pricing']
    assert m.group_of()['alpha.reference'] == 'alpha'
    assert m.cadence == {'changelog_days': 7, 'move_days': 7}
    assert (m.terms, m.probes, m.guards) == ({}, {}, ())
    assert m.exclusions == [('whats-new/*', 'Duplicates the changelog.')]


def test_every_manifest_problem_is_reported_at_once():
    text = (MANIFEST_TOML.replace('changelog_days = 7', 'changelog_days = 0')
            .replace("llms = 'https://", "llms = 'http://")
            .replace("all = ['events']", "all = ['events', 'whats-new/2026-w40']")
            .replace("sections = ['beta.overview', 'beta.reference']",
                     "sections = ['beta.overview', 'alpha.reference']")
            + "\n[stray]\nkey = 1\n")
    with pytest.raises(state.SetupError) as err:
        state.parse_manifest(text)
    assert str(err.value).split('\n') == [
        f"{state.MANIFEST}: unknown table or key 'stray'",
        f'{state.MANIFEST}: [sources] llms must be an https URL',
        f'{state.MANIFEST}: [cadence] changelog_days must be a positive integer',
        f'{state.MANIFEST}: [groups.beta] alpha.reference is already in group alpha',
        f"{state.MANIFEST}: page whats-new/2026-w40 is mapped but matches exclusion 'whats-new/*'",
    ]
    shapes = (MANIFEST_TOML.replace('[guide]\npath = ', 'guide = ').replace('[[exclusion]]', '[exclusion]')
              + "\n[sections]\n'alpha.overview' = 1\n\n[probe]\nid = 'x'\n")
    with pytest.raises(state.SetupError) as err:
        state.parse_manifest(shapes)
    assert str(err.value).split('\n') == [
        f'{state.MANIFEST}: [guide] must be a table',
        f"{state.MANIFEST}: [sections.'alpha.overview'] holds only extra_terms and exclude_terms, as lists",
        f'{state.MANIFEST}: [[exclusion]] must be an array of tables',
        f'{state.MANIFEST}: [[probe]] must be an array of tables',
    ]


def test_a_mis_shaped_table_reports_its_shape_and_nothing_else():
    groups = MANIFEST_TOML[MANIFEST_TOML.index('[groups.alpha]'):]
    with pytest.raises(state.SetupError) as err:
        state.parse_manifest("guide = 'x'\nsources = 1\ncadence = 1\n\n" + groups)
    assert str(err.value).split('\n') == [f'{state.MANIFEST}: [guide] must be a table',
                                          f'{state.MANIFEST}: [sources] must be a table',
                                          f'{state.MANIFEST}: [cadence] must be a table']


@pytest.mark.parametrize('value, ok', [
    ('2026-09-02', True), ('20260902', False), ('2026-W36-3', False), ('2026-02-30', False),
    ('2026-09-02\n', False), (20260902, False),
])
def test_a_date_is_yyyy_mm_dd_and_nothing_else_fromisoformat_takes(value, ok):
    assert state.is_iso_date(value) is ok


PROBE = "\n[[probe]]\nid = 'p'\nsections = ['beta.reference']\n"


@pytest.mark.parametrize('edit, problem', [
    (lambda t: t.replace('[groups.alpha]', '[groups.Alpha]'), '[groups.Alpha] group IDs are [a-z0-9-]'),
    (lambda t: t.replace('[groups.alpha]', "[groups.'alpha!']"), '[groups.alpha!] group IDs are [a-z0-9-]'),
    (lambda t: t.replace("['alpha.overview', 'alpha.reference']", "['alpha', 'alpha.reference']"),
     "[groups.alpha] 'alpha' is not a section ID"),
    (lambda t: t.replace("['alpha.overview', 'alpha.reference']", '["alpha.overview\\n", \'alpha.reference\']'),
     "[groups.alpha] 'alpha.overview\\n' is not a section ID"),
    (lambda t: t.replace("all = ['tools']\nterms = ['env-vars']\n", ''), '[groups.alpha] maps no page'),
    (lambda t: t.replace('[groups.alpha]', '[groups.alpha]\nextra = 1'),
     '[groups.alpha] holds only sections, all and terms'),
    (lambda t: t.split('[groups.alpha]')[0], '[groups] must hold at least one group'),
    (lambda t: t + "\n[sections.'gamma.one']\nextra_terms = ['x']\n", "[sections.'gamma.one'] is not in any group"),
    (lambda t: t.replace("reason = 'Duplicates the changelog.'", ''),
     '[[exclusion]] needs a page pattern and a reason'),
    (lambda t: t + PROBE + PROBE, '[[probe]] needs a unique id'),
    (lambda t: t + PROBE.replace('beta.reference', 'gamma.one'),
     '[[probe]] p: sections must name grouped sections; files is a list'),
    (lambda t: t + PROBE + "files = 'agents/a.md'\n",
     '[[probe]] p: sections must name grouped sections; files is a list'),
])
def test_each_manifest_rule_names_its_table(edit, problem):
    with pytest.raises(state.SetupError) as err:
        state.parse_manifest(edit(MANIFEST_TOML))
    assert str(err.value) == f'{state.MANIFEST}: {problem}'


def test_a_page_listed_under_both_marks_is_a_problem():
    text = MANIFEST_TOML.replace("terms = ['env-vars']", "terms = ['env-vars', 'tools']")
    with pytest.raises(state.SetupError) as err:
        state.parse_manifest(text)
    assert str(err.value) == f'{state.MANIFEST}: [groups.alpha] tools is listed twice'


def test_invalid_toml_is_a_setup_error():
    with pytest.raises(tomllib.TOMLDecodeError) as cause:
        tomllib.loads('[guide\n')
    with pytest.raises(state.SetupError) as err:
        state.parse_manifest('[guide\n')
    assert str(err.value) == f'{state.MANIFEST}: not valid TOML ({cause.value})'


def test_section_terms_and_the_probe_registry_parse():
    text = MANIFEST_TOML + '\n'.join([
        "[sections.'alpha.overview']", "extra_terms = ['alpha-mode']", "exclude_terms = ['ALPHA_TOOL']",
        '', '[[probe]]', "id = 'agent-tools'", "sections = ['beta.reference']", "files = ['agents/a.md']", ''])
    m = state.parse_manifest(text)
    assert m.terms == {'alpha.overview': (['alpha-mode'], ['ALPHA_TOOL'])}
    assert m.probes == {'agent-tools': (['beta.reference'], ['agents/a.md'])}


def test_a_valid_baseline_parses_and_a_broken_one_is_a_setup_error():
    assert state.parse_baseline(baseline_text())['llms'] == ['tools']
    broken = {'sections': {'alpha.overview': {**SECTION, 'changed': '2.1.x'}}}
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline(baseline_text(**broken))
    assert str(err.value) == (f'{state.BASELINE}: section alpha.overview: needs checked, changed,'
                              ' audited and text_hash')
    # A bad block hash, then a readable key: docs text R2.3 keeps out of the repo.
    for entries in ({'1' * 16: 'xyz'}, {'Tools': '0' * 16}):
        with pytest.raises(state.SetupError) as err:
            state.parse_baseline(baseline_text(groups={'alpha': {'blocks': {'tools': entries}, 'snapshot': {}}}))
        assert str(err.value) == (f'{state.BASELINE}: group alpha: needs blocks (page -> key hash -> block hash)'
                                  ' and snapshot (page -> release)')
    with pytest.raises(json.JSONDecodeError) as cause:
        json.loads('{')
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline('{')
    assert str(err.value) == f'{state.BASELINE}: not valid JSON ({cause.value})'


@pytest.mark.parametrize('changes, problem', [
    ({'sections': {'alpha.overview': {**SECTION, 'text_hash': SECTION['text_hash'] + '\n'}}},
     'section alpha.overview: needs checked, changed, audited and text_hash'),
    ({'groups': {'alpha': {'blocks': {'tools': {'1' * 17: '0' * 16}}, 'snapshot': {}}}},
     'group alpha: needs blocks (page -> key hash -> block hash) and snapshot (page -> release)'),
    ({'groups': {'alpha': {'blocks': {'tools': {'1' * 16: '0' * 16 + '\n'}}, 'snapshot': {}}}},
     'group alpha: needs blocks (page -> key hash -> block hash) and snapshot (page -> release)'),
])
def test_a_hash_must_be_the_whole_string(changes, problem):
    '''The hash patterns state.py shares are unanchored, so a check that
    matched only a prefix would take a 17th character or a trailing newline.'''
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline(baseline_text(**changes))
    assert str(err.value) == f'{state.BASELINE}: {problem}'


@pytest.mark.parametrize('value', [None, 2, 5, '4'])
def test_baseline_must_carry_this_codes_format(value):
    raw = json.loads(baseline_text())
    if value is None:
        del raw['format']
    else:
        raw['format'] = value
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline(json.dumps(raw))
    assert str(err.value) == f'{state.BASELINE}: format {value!r} is not 4, the format this code reads'


@pytest.mark.parametrize('drop', [None, 'cited'])
def test_a_later_layout_gets_the_format_message_not_the_key_set_one(drop):
    '''A file of a later format may also carry other keys. The format check
    runs first, so the reader is told both formats and not the key set.'''
    raw = {**json.loads(baseline_text()), 'format': 5, 'extra': 1}
    if drop:
        del raw[drop]
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline(json.dumps(raw))
    assert str(err.value) == f'{state.BASELINE}: format 5 is not 4, the format this code reads'


def test_a_format_3_baseline_names_the_upgrade():
    with pytest.raises(state.SetupError, match='format 3 is not 4') as err:
        state.parse_baseline(json.dumps({'format': 3}))
    assert 'cli.py baseline upgrade' in str(err.value)


def test_pending_must_name_known_sections():
    with pytest.raises(state.SetupError, match='pending'):
        state.parse_baseline(baseline_text(pending=['no.such']))
    assert state.parse_baseline(baseline_text(pending=['alpha.overview']))['pending'] == ['alpha.overview']


@pytest.mark.parametrize('key', ['reference', 'triaged'])
@pytest.mark.parametrize('bad', [None, {'release': '2.1.x', 'date': '2026-09-02'}, {'release': '2.1.900'},
                                 {'release': '2.1.900', 'date': '20260902'}])
def test_reference_and_triaged_are_release_date_stamps(key, bad):
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline(baseline_text(**{key: bad}))
    assert str(err.value) == f'{state.BASELINE}: {key} must be a release and date stamp'


@pytest.mark.parametrize('pending', ['alpha.overview', [1], ['alpha.overview', 'alpha.overview']])
def test_pending_is_a_list_of_distinct_ids(pending):
    with pytest.raises(state.SetupError, match='pending'):
        state.parse_baseline(baseline_text(pending=pending))


ADVANCE = {'release': '2.1.901', 'item': 'x', 'artifact': 'a.md', 'line': '3'}


def test_advances_are_dicts_of_four_strings():
    assert state.parse_baseline(baseline_text(advances=[ADVANCE]))['advances'] == [ADVANCE]
    for bad in ('x', [1], [{**ADVANCE, 'extra': 'x'}], [{**ADVANCE, 'line': 3}], [{**ADVANCE, 'release': '2.1.x'}],
                [{'release': '2.1.901'}]):
        with pytest.raises(state.SetupError) as err:
            state.parse_baseline(baseline_text(advances=bad))
        assert str(err.value) == (f'{state.BASELINE}: advances must be a list of'
                                  ' {release, item, artifact, line} strings')


def test_baseline_holds_exactly_its_nine_keys():
    raw = {**json.loads(baseline_text()), 'extra': 1}
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline(json.dumps(raw))
    assert str(err.value) == (f'{state.BASELINE}: holds exactly format, reference, triaged, pending, advances,'
                                       ' sections, groups, llms and cited')


@pytest.mark.parametrize('cited', [[], {'a.md': []}, {'a.md': {'x.one': 'abc'}}])
def test_cited_maps_each_file_to_section_hashes(cited):
    raw = {**json.loads(baseline_text()), 'cited': cited}
    with pytest.raises(state.SetupError) as err:
        state.parse_baseline(json.dumps(raw))
    assert str(err.value) == f'{state.BASELINE}: cited must map each file to section ID -> text_hash'


def test_dump_baseline_keeps_insertion_order_and_utf8():
    raw = {'format': 4, 'sections': {}, 'groups': {'g': {'blocks': {'p': {'T › b': '1' * 16, 'T › a': '2' * 16}},
                                                         'snapshot': {}}}, 'llms': [], 'cited': {}}
    text = state.dump_baseline(raw)
    assert text.index('T › b') < text.index('T › a')
    assert text.endswith('}\n')


def test_probe_rows_are_read_by_header_and_an_absent_file_has_none():
    assert state.parse_probes(None) == []
    text = '\n'.join(['# Probe log', '',
                      '| Date | Version | Binary | Probe | Outcome | Finding | Flags |',
                      '|---|---|---|---|---|---|---|',
                      '| 2026-10-10 | 2.1.290 | ~/.local/bin/claude | agent-tools | pass | ok | |',
                      '| 2026-10-11 | 2.1.290 | ~/.local/bin/claude | agent-tools | DIVERGES | no Grep | |', ''])
    assert state.parse_probes(text) == [
        state.ProbeRow(date(2026, 10, 10), '2.1.290', 'agent-tools', 'PASS'),
        state.ProbeRow(date(2026, 10, 11), '2.1.290', 'agent-tools', 'DIVERGES')]


def test_an_unreadable_probe_row_is_a_setup_error():
    text = '| Date | Version | Probe | Outcome |\n|---|---|---|---|\n| soon | 2.1.290 | x | PASS |\n'
    with pytest.raises(state.SetupError) as err:
        state.parse_probes(text)
    assert str(err.value) == f"{state.PROBES}: unreadable row '| soon | 2.1.290 | x | PASS |'"


def test_a_row_with_an_empty_probe_cell_is_a_setup_error():
    '''A row with no probe name would count toward no probe's due state, so it is a SetupError, never a row.'''
    text = '| Date | Version | Probe | Outcome |\n|---|---|---|---|\n| 2026-10-10 | 2.1.290 |  | PASS |\n'
    with pytest.raises(state.SetupError) as err:
        state.parse_probes(text)
    assert str(err.value) == f"{state.PROBES}: unreadable row '| 2026-10-10 | 2.1.290 |  | PASS |'"


def test_probe_rows_skip_a_legend_table_and_reject_an_unknown_outcome():
    '''The probe registry's gaps, part (a): a second table, such as a legend, is
    skipped rather than read as rows, and an outcome outside R10.5's words,
    or an empty one, is a SetupError, never a row read as passed.'''
    log = ['| Date | Version | Binary | Probe | Outcome | Finding | Flags |', '|---|---|---|---|---|---|---|',
           '| 2026-10-10 | 2.1.290 | ~/bin/claude | agent-tools | ERROR | no init event | |']
    legend = ['| Outcome | Meaning |', '|---|---|', '| ERROR | the mechanism never fired |']
    text = '\n'.join(['# Probe log', '', *log, '', *legend, ''])
    assert state.parse_probes(text) == [state.ProbeRow(date(2026, 10, 10), '2.1.290', 'agent-tools', 'ERROR')]
    for outcome in ('DIVERGED', ''):
        bad = log[2].replace('| ERROR |', f'| {outcome} |')
        with pytest.raises(state.SetupError) as err:
            state.parse_probes('\n'.join([*log[:2], bad, '']))
        assert str(err.value) == f'{state.PROBES}: unreadable row {bad!r}'


def test_probe_rows_are_read_from_a_log_table_that_follows_a_legend_table():
    '''Each table opens on its own header: a legend above the log table does not decide how the log is read.'''
    legend = ['| Outcome | Meaning |', '|---|---|', '| ERROR | the mechanism never fired |']
    log = ['| Date | Version | Binary | Probe | Outcome | Finding | Flags |', '|---|---|---|---|---|---|---|',
           '| 2026-10-10 | 2.1.290 | ~/bin/claude | agent-tools | DIVERGES | no Grep | |']
    text = '\n'.join(['# Probe log', '', *legend, '', *log, ''])
    assert state.parse_probes(text) == [state.ProbeRow(date(2026, 10, 10), '2.1.290', 'agent-tools', 'DIVERGES')]


@pytest.mark.parametrize('split', ['', 'A note from a hand edit.', '<<<<<<< HEAD'])
def test_a_log_row_cut_off_from_its_table_is_a_setup_error(split):
    '''A blank line, prose or a merge marker inside the log table ends the
    table, as Markdown shows it. The next row was read as a new table's
    header and the rest skipped, so a DIVERGES among them left its probe
    not due.'''
    log = ['| Date | Version | Binary | Probe | Outcome | Finding | Flags |', '|---|---|---|---|---|---|---|',
           '| 2026-10-10 | 2.1.290 | ~/bin/claude | agent-tools | PASS | ok | |']
    cut = ['| 2026-10-11 | 2.1.290 | ~/bin/claude | agent-tools | DIVERGES | no Grep | |',
           '| 2026-10-12 | 2.1.290 | ~/bin/claude | stop-continuation | PASS | ok | |']
    with pytest.raises(state.SetupError) as err:
        state.parse_probes('\n'.join(['# Probe log', '', *log, split, *cut, '']))
    assert str(err.value) == (f'{state.PROBES}: row {cut[0]!r} stands outside a table, so it would be skipped: '
                              'a blank or other line above it ends the log table')


def test_the_probe_log_header_names_the_four_log_columns():
    assert state.is_probe_header('| Date | Version | Binary | Probe | Outcome | Finding | Flags |')
    assert not state.is_probe_header('| Outcome | Meaning |')
    assert not state.is_probe_header('Date Version Probe Outcome')


def test_a_source_decodes_the_working_tree_and_a_commit_alike(tmp_path):
    crlf = 'one\r\ntwo\r\n'
    repo = fixture_repo(tmp_path / 'repo', {'crlf.txt': crlf})
    assert state.Source(repo).read('crlf.txt') == state.Source(repo, 'main').read('crlf.txt') == crlf


def test_a_source_reads_the_working_tree_or_a_commit(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', {'a.txt': 'committed\n', 'sub/b.txt': 'b\n'})
    (repo / 'a.txt').write_text('edited\n')
    assert (state.Source(repo).label, state.Source(repo, 'main').label) == ('the working tree', 'main')
    assert state.Source(repo).read('a.txt') == 'edited\n'
    assert state.Source(repo, 'main').read('a.txt') == 'committed\n'
    assert state.Source(repo, 'main').read('absent.txt') is None
    assert state.Source(repo).read('sub') is None
    assert state.Source(repo, 'main').read('sub') is None  # a tree, not a file
    with pytest.raises(state.SetupError) as err:
        state.Source(repo, 'main').require('absent.txt')
    assert str(err.value) == 'absent.txt: not found in main'
    with pytest.raises(state.SetupError) as err:
        state.Source(repo, 'no-such-ref')
    assert str(err.value) == f'no-such-ref: not a commit in {repo}'


def test_a_source_file_that_is_not_utf8_is_a_setup_error(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', {'a.txt': 'text\n'})
    (repo / 'a.txt').write_bytes(b'\xff')
    git(repo, 'commit', '-qam', 'bytes')
    with pytest.raises(state.SetupError) as err:
        state.Source(repo).read('a.txt')
    assert str(err.value) == f"{repo / 'a.txt'}: not UTF-8 text (invalid start byte at byte 0)"
    with pytest.raises(state.SetupError) as err:
        state.Source(repo, 'main').read('a.txt')
    assert str(err.value) == 'main:a.txt: not UTF-8 text (invalid start byte at byte 0)'


def test_the_fixture_git_helper_reports_gits_stderr(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', {'a.txt': 'text\n'})
    with pytest.raises(RuntimeError) as err:
        git(repo, 'rev-parse', '--verify', 'no-such-ref')
    assert 'Needed a single revision' in str(err.value)


def test_group_terms_fall_back_to_extra_terms_for_a_section_the_guide_lacks():
    grouped = "['beta.overview', 'beta.reference', 'beta.extra']"
    m = state.parse_manifest(MANIFEST_TOML.replace("['beta.overview', 'beta.reference']", grouped)
                             + "\n[sections.'beta.extra']\nextra_terms = ['EXTRA']\n")
    assert state.group_terms(m, guide_text())['beta']['beta.extra'] == {'EXTRA'}


def test_the_fetch_record_sits_beside_latest_docs(tmp_path):
    assert state.fetch_record(tmp_path) == tmp_path / 'latest' / 'fetch.json'


def test_group_terms_join_the_manifest_and_the_guide():
    m = state.parse_manifest(MANIFEST_TOML + "[sections.'alpha.overview']\nextra_terms = ['alpha-mode']\n")
    assert state.group_terms(m, guide_text()) == {
        'alpha': {'alpha.overview': {'ALPHA_TOOL', 'alpha-mode'},
                  'alpha.reference': {'ALPHA_ENV', 'a `tick` inside'}},
        'beta': {'beta.overview': {'BETA_ENV'}, 'beta.reference': {'BetaEvent'}},
    }


def test_the_newest_changelog_is_latest_else_the_bootstrap_snapshot(tmp_path):
    assert state.newest_changelog(tmp_path) is None
    boot = state.snapshot_docs(tmp_path, '2.1.288') / 'changelog.md'
    boot.parent.mkdir(parents=True)
    boot.write_text('x')
    assert state.newest_changelog(tmp_path) == boot
    latest = state.latest_docs(tmp_path) / 'changelog.md'
    latest.parent.mkdir(parents=True)
    latest.write_text('y')
    assert state.newest_changelog(tmp_path) == latest


def test_a_snapshot_page_read_as_other_than_utf8_is_a_setup_error(tmp_path):
    page = state.snapshot_docs(tmp_path, '2.1.900') / 'tools.md'
    page.parent.mkdir(parents=True)
    page.write_bytes(b'ok \xff')
    with pytest.raises(state.SetupError) as err:
        state.snapshot_text(tmp_path, 'tools', '2.1.900')
    assert str(err.value) == f'{page}: not UTF-8 text (invalid start byte at byte 3)'


def test_the_snapshot_copy_checks_every_file_before_it_writes_any(tmp_path):
    '''M5.1 (final review, I3): the second file's conflict refuses the copy
    before the first file is written.'''
    write_tree(state.latest_docs(tmp_path), {'a.md': 'new a\n', 'b.md': 'new b\n'})
    held = state.snapshot_docs(tmp_path, '2.1.902')
    write_tree(held, {'b.md': 'old b\n'})
    with pytest.raises(state.SetupError) as err:
        state.copy_to_snapshot(tmp_path, '2.1.902', {'a': 'a.md', 'b': 'b.md'})
    assert str(err.value) == (f"b: {held / 'b.md'} already holds different text, which another group may have "
                              'baselined; it is never overwritten')
    assert sorted(p.name for p in held.iterdir()) == ['b.md']


def test_a_snapshot_page_with_the_same_blocks_is_no_conflict_and_takes_the_new_bytes(tmp_path):
    '''R7 (owner, 2026-10-20): a page's MDX and Markdown exports cut into the
    same blocks, so every group reads the same baselined text from either
    copy. The new bytes are written, since the verifier greps the snapshot.'''
    write_tree(state.latest_docs(tmp_path), {'a.md': MARKDOWN_PAGE, 'b.md': 'same b\n'})
    held = state.snapshot_docs(tmp_path, '2.1.902')
    write_tree(held, {'a.md': MDX_PAGE, 'b.md': '  same   b\n\n'})
    assert blocks.page_blocks(MDX_PAGE) == blocks.page_blocks(MARKDOWN_PAGE)
    assert state.copy_to_snapshot(tmp_path, '2.1.902', {'a': 'a.md', 'b': 'b.md'}) == held
    assert ((held / 'a.md').read_text(), (held / 'b.md').read_text()) == (MARKDOWN_PAGE, 'same b\n')


def test_a_snapshot_page_that_is_not_utf8_is_a_conflict(tmp_path):
    write_tree(state.latest_docs(tmp_path), {'a.md': 'a\n'})
    held = state.snapshot_docs(tmp_path, '2.1.902') / 'a.md'
    held.parent.mkdir(parents=True)
    held.write_bytes(b'a\xff\n')
    with pytest.raises(state.SetupError) as err:
        state.copy_to_snapshot(tmp_path, '2.1.902', {'a': 'a.md'})
    assert str(err.value) == (f'a: {held} already holds different text, which another group may have '
                              'baselined; it is never overwritten')
    assert held.read_bytes() == b'a\xff\n'


def test_the_default_cache_follows_home(isolated_home):
    assert state.default_cache() == isolated_home / '.cache' / 'agent-skills' / 'cc-guide'


CITE = '# cc-guide: alpha.overview @2.1.900'


def test_citing_files_reads_tracked_files_outside_the_excluded_trees_once(tmp_path):
    '''R4.2 and R5: the scan reads tracked files outside specs/, runtimes/,
    review/ and the guide. A tracked symlink is git's link text, so the file
    it points at is read once, in the working tree and at a ref alike.'''
    repo = fixture_repo(tmp_path / 'repo', {
        'hooks/gate.sh': '#!/bin/sh\n' + CITE + '\nexit 0\n',
        'rules/style.md': '---\npaths: x\n' + CITE + '\n---\n',
        'notes.md': 'No citation here.\n',
        'specs/plan.md': CITE + '\n',
        'runtimes/agent.md': CITE + '\n',
        'review/r.md': CITE + '\n',
        'specs/guides/claude-code-customization-guide.md': '<!-- cc-guide:stamp -->\n',
    })
    (repo / '.claude' / 'rules').mkdir(parents=True)
    (repo / '.claude' / 'rules' / 'style.md').symlink_to('../../rules/style.md')
    git(repo, 'add', '-A')
    git(repo, 'commit', '-qm', 'link the rule')
    (repo / 'hooks' / 'gate.sh').write_text('#!/bin/sh\nexit 0\n' + CITE + '\n')
    (repo / 'hooks' / 'new.sh').write_text(CITE + '\n')
    guide_path = 'specs/guides/claude-code-customization-guide.md'
    tree = state.citing_files(state.Source(repo), guide_path)
    assert sorted(tree) == ['hooks/gate.sh', 'rules/style.md']
    assert tree['hooks/gate.sh'] == '#!/bin/sh\nexit 0\n' + CITE + '\n'
    committed = state.citing_files(state.Source(repo, 'main'), guide_path)
    assert sorted(committed) == ['hooks/gate.sh', 'rules/style.md']
    assert committed['hooks/gate.sh'] == '#!/bin/sh\n' + CITE + '\nexit 0\n'


@pytest.mark.parametrize('key', ['color.grep', 'color.ui'])
def test_the_scan_names_files_plainly_under_forced_git_color(tmp_path, key):
    '''Under color.grep=always or color.ui=always, git wraps each name that
    `git grep -l` prints in ANSI escapes, even into a pipe. The setting goes
    in the fixture repo's own config: isolated_home hides only the user's.'''
    repo = fixture_repo(tmp_path / 'repo', {'hooks/gate.sh': '#!/bin/sh\n' + CITE + '\nexit 0\n', 'notes.md': 'text\n'})
    git(repo, 'config', key, 'always')
    assert state.Source(repo).grep(state.CITE_SHAPED_ERE, ()) == ['hooks/gate.sh']
    assert state.Source(repo, 'main').grep(state.CITE_SHAPED_ERE, ()) == ['hooks/gate.sh']


@pytest.mark.parametrize('key', ['color.grep', 'color.ui'])
def test_the_citing_files_are_read_under_forced_git_color(tmp_path, key):
    '''An escaped name names no file, so citing_files raised SetupError and
    the lint, a commit gate, exited 2 for as long as any file cited the guide.'''
    repo = fixture_repo(tmp_path / 'repo', {'hooks/gate.sh': '#!/bin/sh\n' + CITE + '\nexit 0\n', 'notes.md': 'text\n'})
    git(repo, 'config', key, 'always')
    for ref in (None, 'main'):
        assert list(state.citing_files(state.Source(repo, ref), 'guide.md')) == ['hooks/gate.sh']


def test_no_citation_anywhere_reads_no_file(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', {'a.txt': 'text\n'})
    assert state.citing_files(state.Source(repo), 'guide.md') == {}
    assert state.citing_files(state.Source(repo, 'main'), 'guide.md') == {}


def test_the_git_pattern_matches_the_python_pattern(tmp_path):
    '''CITE_SHAPED_ERE is guide.CITE_SHAPED_RE spelled for git grep -E.'''
    lines = ['# cc-guide: x', '  # cc-guide: x', '\t#cc-guide:', '<!--cc-guide: x', '<!--  cc-guide: x',
             'x # cc-guide: x', "'# cc-guide: x'", '## cc-guide: x', '<!-- /cc-guide:stamp -->', '#  cc-guide x']
    repo = fixture_repo(tmp_path / 'repo', {f'f{n}.txt': line + '\n' for n, line in enumerate(lines)})
    found = set(state.Source(repo).grep(state.CITE_SHAPED_ERE, ()))
    assert found == {f'f{n}.txt' for n, line in enumerate(lines) if guide.CITE_SHAPED_RE.match(line)}
    assert len(found) == 5


def test_a_git_grep_failure_is_a_setup_error(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', {'a.txt': 'text\n'})
    with pytest.raises(state.SetupError) as err:
        state.Source(repo).grep('(', ())
    where, sep, reason = str(err.value).partition(': ')  # git's own text, which varies by version, follows
    assert (where, sep) == ('git grep in the working tree', ': ')
    assert reason


def test_a_tracked_name_that_is_not_utf8_is_a_setup_error(tmp_path):
    '''A tree entry's name is raw bytes to git, so a commit can track one that
    the checkout's file system may refuse (macOS's does); the decode of git
    grep's output raised UnicodeDecodeError instead of the module's
    SetupError. The message names the entry, escaped.'''
    repo = fixture_repo(tmp_path / 'repo', {'a.txt': CITE + '\n'})
    blob = git(repo, 'rev-parse', 'HEAD:a.txt').strip()
    git(repo, 'update-index', '--add', '--cacheinfo', f'100644,{blob},bad\udcff.txt')
    git(repo, 'commit', '-qm', 'a name that is not UTF-8')
    with pytest.raises(state.SetupError) as err:
        state.Source(repo, 'main').grep(state.CITE_SHAPED_ERE, ())
    assert str(err.value) == r'git grep in main: a tracked file name is not UTF-8 text: bad\xff.txt'


SKILL_TREE = {'skills/demo/SKILL.md': 'a\n', 'skills/demo/beside.md': 'b\n', 'skills/demo/references/a.md': 'c\n',
              'skills/demo/references/deep/b.md': 'd\n', 'skills/demo/README.md': 'e\n',
              'skills/demo/references/README.md': 'f\n', 'skills/demo/scripts/notes.md': 'g\n',
              'skills/demo/references/scripts/x.md': 'h\n', 'skills/demo/data.txt': 'i\n',
              '.claude/skills/local/SKILL.md': 'j\n', '.claude/skills/local/ref.md': 'k\n',
              'runtimes/gemini/skills/demo/SKILL.md': 'l\n', 'runtimes/gemini/skills/demo/x.md': 'm\n'}


def test_covered_files_are_a_skills_on_demand_markdown(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', SKILL_TREE)
    source = state.Source(repo)
    assert state.covered_files(source, 'skills/demo/SKILL.md') == [
        'skills/demo/beside.md', 'skills/demo/references/a.md', 'skills/demo/references/deep/b.md']
    assert state.covered_files(source, '.claude/skills/local/SKILL.md') == ['.claude/skills/local/ref.md']
    assert state.covered_files(source, 'runtimes/gemini/skills/demo/SKILL.md') == []
    assert state.covered_files(source, 'skills/demo/beside.md') == []
    write_tree(repo, {'skills/demo/new.md': 'n\n'})
    git(repo, 'add', 'skills/demo/new.md')
    assert 'skills/demo/new.md' in state.covered_files(source, 'skills/demo/SKILL.md')
    assert 'skills/demo/new.md' not in state.covered_files(state.Source(repo, 'HEAD'), 'skills/demo/SKILL.md')


# Each of these is a file that a looser reading of "a skill's own SKILL.md"
# would take for one: a deeper SKILL.md, a longer name, a nested prefix, a
# folder level too few. Each has a tracked sibling that the looser reading
# would cover.
NOT_A_SKILL_MD = ['skills/demo/references/SKILL.md', 'skills/demo/SKILL.mdx', 'skills/demo/SKILL.md.bak',
                  'skills/demo/skill.md', 'x/skills/demo/SKILL.md', 'skills/SKILL.md', '.claude/skills/SKILL.md',
                  '.claude/x/skills/demo/SKILL.md', 'claude/skills/demo/SKILL.md', 'x/.claude/skills/demo/SKILL.md']


def test_only_a_skills_own_skill_md_covers_files(tmp_path):
    files = {path: 'a\n' for path in NOT_A_SKILL_MD}
    files |= {path.rsplit('/', 1)[0] + '/other.md': 'b\n' for path in NOT_A_SKILL_MD}
    repo = fixture_repo(tmp_path / 'repo', files | {'skills/demo/SKILL.md': 'c\n'})
    for ref in (None, 'main'):
        for path in NOT_A_SKILL_MD:
            assert state.covered_files(state.Source(repo, ref), path) == [], path


NAMES_TREE = {
    'skills/demo/SKILL.md': 'a\n',
    # a deeper SKILL.md is not the path itself, and NOTREADME.md is not README.md
    'skills/demo/references/SKILL.md': 'b\n', 'skills/demo/references/NOTREADME.md': 'c\n',
    # a name that only holds `scripts` is no scripts folder
    'skills/demo/scripts.md': 'd\n', 'skills/demo/my-scripts/a.md': 'e\n', 'skills/demo/scripts-notes/b.md': 'f\n',
    # README.md at depth, and a scripts folder at depth
    'skills/demo/README.md': 'g\n', 'skills/demo/references/deep/README.md': 'h\n',
    'skills/demo/scripts/deep/c.md': 'i\n', 'skills/demo/references/a/scripts/b/c.md': 'j\n',
    # a name that only starts with `.md` is no Markdown file
    'skills/demo/a.mdx': 'k\n', 'skills/demo/b.md.txt': 'l\n', 'skills/demo/c.markdown': 'm\n',
    'skills/demo/noext': 'n\n',
    # near neighbors of the skill folder
    'skills/demo-two/SKILL.md': 'o\n', 'skills/demo-two/x.md': 'p\n', 'skills/demo.md': 'q\n',
    'skills/other/y.md': 'r\n', '.claude/skills/demo/z.md': 's\n',
    # a skill folder that is itself named scripts: only a scripts folder below it counts
    'skills/scripts/SKILL.md': 't\n', 'skills/scripts/a.md': 'u\n', 'skills/scripts/references/b.md': 'v\n',
    'skills/scripts/scripts/c.md': 'w\n',
}


def test_a_skill_covers_every_markdown_file_but_the_three_the_rule_names(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', NAMES_TREE)
    for ref in (None, 'main'):
        source = state.Source(repo, ref)
        assert state.covered_files(source, 'skills/demo/SKILL.md') == [
            'skills/demo/my-scripts/a.md', 'skills/demo/references/NOTREADME.md', 'skills/demo/references/SKILL.md',
            'skills/demo/scripts-notes/b.md', 'skills/demo/scripts.md']
        assert state.covered_files(source, 'skills/scripts/SKILL.md') == [
            'skills/scripts/a.md', 'skills/scripts/references/b.md']


def test_tracked_under_lists_every_tracked_file_in_one_folder_sorted(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', NAMES_TREE)
    expected = sorted(path for path in NAMES_TREE if path.startswith('skills/demo/'))
    assert len(expected) == 14
    for ref in (None, 'main'):
        source = state.Source(repo, ref)
        assert source.tracked_under('skills/demo') == expected
        assert source.tracked_under('skills/none') == []


# Folder names that a shell, a glob, a quote or a line split would mangle.
ODD_FOLDERS = ['sp ace', '\u00e9', 'a*', 'a[b]', "q'uote", '#hash', 'new\nline', 'a?c', 'back\\slash']


def test_a_skill_folder_with_odd_characters_is_read_literally(tmp_path):
    files = {'skills/ab/q.md': 'a\n', 'skills/aXb/s.md': 'b\n', 'skills/a/t.md': 'c\n', 'skills/abc/u.md': 'd\n'}
    for folder in ODD_FOLDERS:
        files |= {f'skills/{folder}/SKILL.md': 'e\n', f'skills/{folder}/x.md': 'f\n',
                  f'skills/{folder}/references/y z.md': 'g\n'}
    repo = fixture_repo(tmp_path / 'repo', files)
    for ref in (None, 'main'):
        source = state.Source(repo, ref)
        for folder in ODD_FOLDERS:
            assert state.covered_files(source, f'skills/{folder}/SKILL.md') == [
                f'skills/{folder}/references/y z.md', f'skills/{folder}/x.md'], folder


def test_covered_files_are_the_tracked_ones_read_where_the_source_reads(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', SKILL_TREE)
    write_tree(repo, {'skills/demo/untracked.md': 'u\n'})  # never added
    git(repo, 'rm', '-q', 'skills/demo/beside.md')
    git(repo, 'rm', '-q', '--cached', 'skills/demo/references/a.md')  # still on disk, no longer tracked
    git(repo, 'commit', '-qm', 'drop two')
    kept = ['skills/demo/references/deep/b.md']
    assert state.covered_files(state.Source(repo), 'skills/demo/SKILL.md') == kept
    assert state.covered_files(state.Source(repo, 'HEAD'), 'skills/demo/SKILL.md') == kept
    assert state.covered_files(state.Source(repo, 'HEAD~1'), 'skills/demo/SKILL.md') == [
        'skills/demo/beside.md', 'skills/demo/references/a.md', 'skills/demo/references/deep/b.md']


def test_tracked_under_sorts_the_names_whatever_order_git_prints(tmp_path, monkeypatch):
    printed = b'skills/demo/b.md\0skills/demo/B.md\0skills/demo/a/z.md\0skills/demo/a.md\0'
    monkeypatch.setattr(state.subprocess, 'run', lambda args, **kw: subprocess.CompletedProcess(args, 0, printed, b''))
    for ref in (None, 'main'):
        assert state.Source(tmp_path, ref).tracked_under('skills/demo') == [
            'skills/demo/B.md', 'skills/demo/a.md', 'skills/demo/a/z.md', 'skills/demo/b.md']


def test_a_covered_file_removed_from_disk_is_not_covered_in_the_working_tree(tmp_path):
    '''git ls-files reads the index, so a file removed with plain rm, its deletion not staged, is still
    listed. The citation scan (git grep) skips such a file, and a covered file is one the source can read.'''
    repo = fixture_repo(tmp_path / 'repo', SKILL_TREE)
    (repo / 'skills/demo/beside.md').unlink()
    assert state.Source(repo).tracked_under('skills/demo/references') == [
        'skills/demo/references/README.md', 'skills/demo/references/a.md', 'skills/demo/references/deep/b.md',
        'skills/demo/references/scripts/x.md']
    assert 'skills/demo/beside.md' in state.Source(repo).tracked_under('skills/demo')
    assert state.covered_files(state.Source(repo), 'skills/demo/SKILL.md') == [
        'skills/demo/references/a.md', 'skills/demo/references/deep/b.md']
    assert state.covered_files(state.Source(repo, 'HEAD'), 'skills/demo/SKILL.md') == [
        'skills/demo/beside.md', 'skills/demo/references/a.md', 'skills/demo/references/deep/b.md']
    shutil.rmtree(repo / 'skills/demo/references')
    assert state.covered_files(state.Source(repo), 'skills/demo/SKILL.md') == []
    assert state.covered_files(state.Source(repo, 'HEAD'), 'skills/demo/SKILL.md') == [
        'skills/demo/beside.md', 'skills/demo/references/a.md', 'skills/demo/references/deep/b.md']
    git(repo, 'add', '-A')  # staging the deletions changes nothing the source can read
    assert state.covered_files(state.Source(repo), 'skills/demo/SKILL.md') == []


def test_a_staged_covered_file_removed_from_disk_is_not_covered(tmp_path):
    repo = fixture_repo(tmp_path / 'repo', SKILL_TREE)
    write_tree(repo, {'skills/demo/new.md': 'n\n'})
    git(repo, 'add', 'skills/demo/new.md')
    assert 'skills/demo/new.md' in state.covered_files(state.Source(repo), 'skills/demo/SKILL.md')
    (repo / 'skills/demo/new.md').unlink()
    assert 'skills/demo/new.md' not in state.covered_files(state.Source(repo), 'skills/demo/SKILL.md')


def test_a_git_failure_listing_a_folder_is_a_setup_error(tmp_path):
    (tmp_path / 'plain').mkdir()
    with pytest.raises(state.SetupError) as err:
        state.Source(tmp_path / 'plain').tracked_under('skills/demo')
    where, sep, reason = str(err.value).partition(': ')  # git's own text, which varies by version, follows
    assert (where, sep) == ('git ls-files in the working tree', ': ')
    assert reason
    repo = fixture_repo(tmp_path / 'repo', SKILL_TREE)
    source = state.Source(repo, 'main')
    git(repo, 'update-ref', '-d', 'refs/heads/main')
    with pytest.raises(state.SetupError) as err:
        source.tracked_under('skills/demo')
    where, sep, reason = str(err.value).partition(': ')
    assert (where, sep) == ('git ls-tree in main', ': ')
    assert reason
    with pytest.raises(state.SetupError):
        state.covered_files(source, 'skills/demo/SKILL.md')


@pytest.mark.parametrize('ref, where', [(None, 'git ls-files in the working tree'), ('main', 'git ls-tree in main')])
def test_a_tracked_name_that_is_not_utf8_is_a_setup_error_in_a_folder_listing(tmp_path, ref, where):
    repo = fixture_repo(tmp_path / 'repo', SKILL_TREE)
    blob = git(repo, 'rev-parse', 'HEAD:skills/demo/beside.md').strip()
    git(repo, 'update-index', '--add', '--cacheinfo', f'100644,{blob},skills/demo/bad\udcff.md')
    git(repo, 'commit', '-qm', 'a name that is not UTF-8')
    with pytest.raises(state.SetupError) as err:
        state.Source(repo, ref).tracked_under('skills/demo')
    assert str(err.value) == rf'{where}: a tracked file name is not UTF-8 text: skills/demo/bad\xff.md'


def test_a_snapshot_names_each_baselined_block_and_gives_its_text(docs_dir):
    '''A packet shows a missing block's baselined text, read from the page's
    snapshot by key hash with the lookup that names it (R2.3).'''
    s = fixture_state(docs_dir)
    payload = blocks.key_hash('Events › Payload')
    assert state.block_namer(s, 'beta', fixture_snapshot)('events', payload) == 'Events › Payload'
    assert state.baselined_text(s, 'beta', fixture_snapshot)('events', payload) == (
        '## Payload\nThe payload carries `BETA_ENV`.')
    assert state.block_namer(s, 'beta', state.no_snapshot)('events', payload) == payload
    assert state.baselined_text(s, 'beta', state.no_snapshot)('events', payload) is None
    assert state.baselined_text(s, 'beta', fixture_snapshot)('events', '0' * 16) is None


PROBE_TABLES = "\n[[probe]]\nid = 'p1'\nsections = ['beta.reference']\nguard = true\n" \
               "\n[[probe]]\nid = 'p2'\nsections = ['beta.reference']\n"


def test_the_guard_flag_marks_the_guard_probes():
    m = state.parse_manifest(MANIFEST_TOML + PROBE_TABLES)
    assert (list(m.probes), m.guards) == (['p1', 'p2'], ('p1',))


def test_a_non_boolean_guard_is_a_manifest_problem():
    with pytest.raises(state.SetupError, match=r"\[\[probe\]\] p1: guard must be true or false"):
        state.parse_manifest(MANIFEST_TOML + PROBE_TABLES.replace('guard = true', "guard = 'yes'"))


@pytest.mark.parametrize('retired', ['probe_days = 7', 'audit_days = 30'])
def test_a_manifest_with_a_retired_cadence_key_is_refused(retired):
    with pytest.raises(state.SetupError, match=r"\[cadence\] unknown key '" + retired.split(' ')[0] + "'"):
        state.parse_manifest(MANIFEST_TOML.replace('move_days = 7', 'move_days = 7\n' + retired))
