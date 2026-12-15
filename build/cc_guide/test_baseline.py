'''Tests for baseline.py: R2.4's stamp rule, R11.1's derivation and R12.3's
replay over it, and each `baseline` subcommand's effect on the state or a
citing file (drift spec R7). The write sets on disk are test_cli.py's.'''
import copy
import re
import subprocess
from datetime import date
from pathlib import Path

import pytest

import baseline
import blocks
import cc_fixtures
import check
import guide
import lint
import state
from docs import Release
from cc_fixtures import (DOCS, DROPPED_MANIFEST, EXTRA_MANIFEST, FIXTURE_CHANGED, GUIDE_IDS, MANIFEST_TOML,  # noqa: F401
                         MDX_PAGE, NO_BETA_GUIDE, NO_BETA_MANIFEST, docs_dir, fixture_snapshot, fixture_state,
                         guide_text, isolated_home, with_extra, without_beta_reference, write_tree)

REPO = Path(__file__).resolve().parents[2]
MANIFEST = state.parse_manifest(MANIFEST_TOML)
ENV = 'Environment variables'
EXTRA = state.parse_manifest(EXTRA_MANIFEST)
DROPPED = state.parse_manifest(DROPPED_MANIFEST)
GAMMA_MANIFEST = MANIFEST_TOML.replace('[[exclusion]]', "[groups.gamma]\nsections = ['gamma.overview']\nterms = ['env-vars']\n\n[[exclusion]]")
GAMMA_GUIDE = guide_text() + '## 3. Gamma\n<!-- cc: gamma.overview -->\n\nGamma reads `PIPE_ENV`.\n'
GAMMA_GROUP = "[groups.gamma]\nsections = ['gamma.overview']\nterms = ['env-vars']\n\n[[exclusion]]"
NO_REFERENCE = MANIFEST_TOML.replace("sections = ['alpha.overview', 'alpha.reference']", "sections = ['alpha.overview']")
# A recorded text_hash that no section holds now, as a hash that `cite` recorded before an accept.
OLD_HASH = 'sha256:' + 'ab' * 32


def section_hash(text, sid):
    return guide.text_hash({s.id: s for s in guide.sections(text)}[sid].text)


def hashed(*keys):
    '''Block keys as baseline.json stores them (R2.3).'''
    return [blocks.key_hash(k) for k in keys]


def unanchored(text):
    return '\n'.join(line for line in text.split('\n') if not line.startswith('<!-- cc: '))


@pytest.mark.parametrize('newest, citers, expected', [
    ('2.1.300', [], '2.1.300'),
    ('2.1.300', ['2.1.299'], '2.1.300'),
    ('2.1.300', ['2.1.300'], '2.1.300.1'),
    ('2.1.300', ['2.1.299', '2.1.300.1'], '2.1.300.2'),
    ('2.1.300', ['2.1.301'], '2.1.301.1'),
])
def test_a_new_changed_exceeds_every_citer_stamp(newest, citers, expected):
    assert baseline.next_changed(newest, citers) == expected


def test_init_writes_the_format_first_and_an_empty_cited_map_last(docs_dir):
    s = fixture_state(docs_dir)
    assert list(s) == ['format', 'reference', 'triaged', 'pending', 'advances', 'sections', 'groups', 'llms', 'cited']
    assert (s['format'], s['cited']) == (4, {})


def test_init_sets_the_reference_and_the_cursor_at_the_init_release(docs_dir):
    s = fixture_state(docs_dir)
    stamp = {'release': cc_fixtures.FIXTURE_RELEASE, 'date': cc_fixtures.FIXTURE_DAY}
    assert (s['reference'], s['triaged'], s['pending'], s['advances']) == (stamp, stamp, [], [])


def format3(checked):
    '''A format-3 baseline whose sections carry these checked stamps, as (release, date).'''
    stamp = {'release': '2.1.1', 'date': '2026-01-01'}
    return {'format': 3,
            'sections': {sid: {'checked': {'release': r, 'date': d}, 'changed': r, 'audited': stamp,
                               'text_hash': 'sha256:' + '0' * 64} for sid, (r, d) in checked.items()},
            'groups': {'g': {'blocks': {}, 'snapshot': {}}}, 'llms': ['tools'], 'cited': {}}


def test_upgrade_keeps_the_reference_at_the_lowest_checked_release():
    raw = format3({'a.x': ('2.1.345', '2026-12-10'), 'a.y': ('2.1.346', '2026-12-12')})
    new = baseline.upgrade(raw)
    assert new['format'] == 4
    assert new['reference'] == {'release': '2.1.345', 'date': '2026-12-10'}
    assert new['triaged'] == {'release': '2.1.346', 'date': '2026-12-12'}
    assert new['pending'] == ['a.x'] and new['advances'] == []
    assert list(new)[:5] == ['format', 'reference', 'triaged', 'pending', 'advances']
    assert list(new)[5:] == ['sections', 'groups', 'llms', 'cited']
    assert raw['format'] == 3 and 'pending' not in raw


def test_upgrade_orders_checked_stamps_by_release_then_date():
    raw = format3({'a.x': ('2.1.345', '2026-12-11'), 'a.y': ('2.1.345', '2026-12-10'), 'a.z': ('2.1.1000', '2026-12-01'),
                   'a.w': ('2.1.345.1', '2026-12-09')})
    new = baseline.upgrade(raw)
    assert new['reference'] == {'release': '2.1.345', 'date': '2026-12-10'}
    assert new['triaged'] == {'release': '2.1.1000', 'date': '2026-12-01'}
    assert new['pending'] == ['a.x', 'a.y', 'a.w']


def test_upgrade_of_a_uniform_baseline_has_nothing_pending():
    new = baseline.upgrade(format3({'a.x': ('2.1.345', '2026-12-10'), 'a.y': ('2.1.345', '2026-12-10')}))
    assert new['reference'] == new['triaged'] and new['pending'] == []


def test_upgrade_shares_no_structure_with_its_input():
    raw = format3({'a.x': ('2.1.345', '2026-12-10'), 'a.y': ('2.1.346', '2026-12-12')})
    before = copy.deepcopy(raw)
    new = baseline.upgrade(raw)
    new['sections']['a.x']['checked']['release'] = '9.9.9'
    new['groups']['g']['snapshot']['p'] = '9.9.9'
    new['reference']['release'] = '9.9.9'
    assert raw == before


def test_upgrade_keeps_the_sections_groups_llms_and_cited_untouched():
    raw = format3({'a.x': ('2.1.345', '2026-12-10')})
    new = baseline.upgrade(raw)
    assert all(new[k] == raw[k] for k in ('sections', 'groups', 'llms', 'cited'))


def test_derive_changed_aligns_by_parent_and_heading():
    refresh = unanchored(guide_text())
    july = refresh.replace('Set `ALPHA_ENV`;', 'Set `OLD_ENV`;')
    assert july != refresh
    assert baseline.derive_changed(july, refresh, guide_text()) == {
        'alpha.overview': '2.1.219', 'alpha.reference': '2.1.288',
        'beta.overview': '2.1.219', 'beta.reference': '2.1.219'}


def test_derive_changed_refuses_a_section_the_refresh_lacks():
    current = guide_text().replace('### Reference ⚠\n<!-- cc: beta.reference', '### Renamed\n<!-- cc: beta.reference')
    with pytest.raises(state.SetupError) as err:
        baseline.derive_changed(unanchored(guide_text()), unanchored(guide_text()), current)
    assert str(err.value) == "R11.1: section beta.reference ('### Renamed') is not in the c33bc99 guide"


def history(ref, path):
    '''The guide at ref, read from git at path. The path is an argument, since
    79ad04f moved the guide after the refresh commit and before 18b4a71.
    A clone without ref (a shallow one) skips; any other git failure fails.'''
    present = subprocess.run(['git', 'cat-file', '-e', f'{ref}^{{commit}}'], cwd=REPO, capture_output=True)
    if present.returncode != 0:
        pytest.skip(f'{ref} is not in this clone (a shallow clone?)')
    proc = subprocess.run(['git', 'show', f'{ref}:{path}'], cwd=REPO,
                          capture_output=True, encoding='utf-8')
    if proc.returncode != 0:
        pytest.fail(f'git show {ref}:{path} failed: {proc.stderr.strip()}')
    return proc.stdout


def test_history_skips_only_for_a_commit_this_clone_lacks():
    '''A missing path at a present commit fails rather than hiding as a skip.'''
    with pytest.raises(pytest.skip.Exception):
        history('0' * 40, baseline.OLD_GUIDE_PATH)
    with pytest.raises((pytest.skip.Exception, pytest.fail.Exception)) as err:
        history('HEAD', 'no/such/guide.md')
    assert err.type is pytest.fail.Exception
    assert 'no/such/guide.md' in str(err.value)


def test_r11_derivation_from_the_real_history():
    changed = baseline.derive_changed(history(baseline.JULY[0], baseline.OLD_GUIDE_PATH),
                                      history(baseline.REFRESH[0], baseline.OLD_GUIDE_PATH),
                                      history(*baseline.ANCHORED))
    assert sorted(sid for sid, release in changed.items() if release == '2.1.219') == [
        'lean.ceremony', 'lean.overview', 'rules.auto-memory', 'rules.overview',
        'skills.description', 'skills.overview']
    assert sum(1 for release in changed.values() if release == '2.1.288') == 32


def test_the_replay_flags_the_citers_of_drifted_sections_and_not_the_control():
    '''R12.3: with `changed` derived from the real history as R11.1 does,
    fixture citers stamped @2.1.219 of subagents.tools and hooks.patterns
    are stale, and a control citing skills.description is not.'''
    changed = baseline.derive_changed(
        history(baseline.JULY[0], baseline.OLD_GUIDE_PATH), history(baseline.REFRESH[0], baseline.OLD_GUIDE_PATH),
        history(*baseline.ANCHORED))
    s = {'sections': {sid: {'changed': release} for sid, release in changed.items()}, 'cited': {}}
    citations, problems = guide.read_citations({
        'agents/replay.md': '---\nname: replay\n# cc-guide: subagents.tools @2.1.219\n---\n',
        'hooks/replay.sh': '#!/bin/sh\n# cc-guide: hooks.patterns @2.1.219\n',
        'skills/control/SKILL.md': '---\nname: control\n# cc-guide: skills.description @2.1.219\n---\n'})
    assert problems == []
    assert lint.stale_citations(citations, s) == [('agents/replay.md', ['subagents.tools']),
                                                   ('hooks/replay.sh', ['hooks.patterns'])]


def test_the_history_tests_pass_with_the_working_tree_guide_edited(monkeypatch):
    '''G3: a heading edit and a section created after init change neither
    history test, since neither reads the working-tree guide.'''
    guide_file = (REPO / 'specs/guides/claude-code-customization-guide.md').resolve()
    real = Path.read_text

    def edited(self, *args, **kwargs):
        text = real(self, *args, **kwargs)
        if self.resolve() != guide_file:
            return text
        return re.sub(r'(?m)^(##+ .+)$', r'\1 (edited)', text) + '\n## Added later\n<!-- cc: added.later -->\n'
    monkeypatch.setattr(Path, 'read_text', edited)
    test_r11_derivation_from_the_real_history()
    test_the_replay_flags_the_citers_of_drifted_sections_and_not_the_control()


def test_init_baselines_each_groups_selected_blocks(docs_dir):
    s = fixture_state(docs_dir)
    assert list(s['sections']) == GUIDE_IDS
    assert s['sections']['alpha.reference']['changed'] == '2.1.899'
    assert s['sections']['alpha.overview']['checked'] == {'release': '2.1.900', 'date': '2026-09-02'}
    assert {p: list(keys) for p, keys in s['groups']['alpha']['blocks'].items()} == {
        'tools': hashed('Tools', 'Tools › Options', 'Tools › Options › `--fast`'),
        'env-vars': hashed(f'{ENV} › `ALPHA_ENV`', f'{ENV} › `ALPHA_ENV`#2', f'{ENV} › Examples')}
    assert {p: list(keys) for p, keys in s['groups']['beta']['blocks'].items()} == {
        'events': hashed('Events', 'Events › Payload'),
        'env-vars': hashed(f'{ENV} › `BETA_ENV`'),
        'platform:pricing': hashed('(intro)', 'Rates')}
    assert s['groups']['beta']['snapshot'] == {'events': '2.1.900', 'env-vars': '2.1.900',
                                               'platform:pricing': '2.1.900'}
    assert s['llms'] == ['env-vars', 'events', 'plugins/components', 'tools']


def test_init_gives_a_section_without_a_derived_changed_its_release(docs_dir):
    s = baseline.init(state.parse_manifest(EXTRA_MANIFEST), with_extra(guide_text()), docs_dir,
                      '2.1.900', '2026-09-02', FIXTURE_CHANGED)
    assert s['sections']['alpha.extra']['changed'] == '2.1.900'
    assert {i: v['changed'] for i, v in s['sections'].items() if i != 'alpha.extra'} == FIXTURE_CHANGED


def test_the_history_reference_is_the_guide_at_plan_35s_commit():
    '''R11.1: the map from heading to ID is the first guide with anchors, read at
    the guide's present path, not OLD_GUIDE_PATH.'''
    assert baseline.ANCHORED == ('18b4a71', 'specs/guides/claude-code-customization-guide.md')
    assert baseline.ANCHORED[1] != baseline.OLD_GUIDE_PATH


def test_init_leaves_a_page_the_snapshot_lacks_unbaselined(docs_dir):
    (docs_dir / 'events.md').unlink()
    s = fixture_state(docs_dir)
    assert 'events' not in s['groups']['beta']['blocks']
    assert 'events' not in s['groups']['beta']['snapshot']


def test_init_refuses_anchors_that_disagree_with_the_manifest(docs_dir):
    text = guide_text().replace('<!-- cc: beta.reference -->', '<!-- cc: beta.other -->')
    with pytest.raises(state.SetupError) as err:
        baseline.init(MANIFEST, text, docs_dir, '2.1.900', '2026-09-02', FIXTURE_CHANGED)
    assert str(err.value) == ('section beta.reference is in manifest.toml but not the guide\n'
                              'section beta.other is in the guide but not manifest.toml')


def test_accept_records_the_hash_and_substantive_also_sets_changed(docs_dir):
    s = fixture_state(docs_dir)
    edited = guide_text().replace('Alpha uses', 'Alpha now uses')
    editorial = baseline.accept(s, edited, ['alpha.overview'], False, '2.1.902')
    by_id = {x.id: x for x in guide.sections(edited)}
    assert editorial['sections']['alpha.overview']['text_hash'] == guide.text_hash(by_id['alpha.overview'].text)
    assert editorial['sections']['alpha.overview']['changed'] == '2.1.900'
    substantive = baseline.accept(s, edited, ['alpha.overview'], True, '2.1.902')
    assert substantive['sections']['alpha.overview']['changed'] == '2.1.902'
    assert (substantive['sections']['alpha.overview']['text_hash']
            == editorial['sections']['alpha.overview']['text_hash'])
    bumped = baseline.accept(s, edited, ['alpha.overview'], True, '2.1.902', {'alpha.overview': ['2.1.902']})
    assert bumped['sections']['alpha.overview']['changed'] == '2.1.902.1'
    assert s == fixture_state(docs_dir)


def test_record_cites_keeps_each_cited_sections_hash_sorted_and_drops_absent_files(docs_dir):
    s = fixture_state(docs_dir)
    s['cited'] = {'gone.sh': {'alpha.overview': 'sha256:' + '0' * 64}}
    new = baseline.record_cites(s, {'z.sh': ('beta.overview', 'alpha.overview'), 'a.sh': ('alpha.overview',)},
                                {'a.sh', 'z.sh'})
    h = {sid: s['sections'][sid]['text_hash'] for sid in s['sections']}
    assert new['cited'] == {'a.sh': {'alpha.overview': h['alpha.overview']},
                            'z.sh': {'alpha.overview': h['alpha.overview'], 'beta.overview': h['beta.overview']}}
    assert list(new['cited']) == ['a.sh', 'z.sh'] and list(new['cited']['z.sh']) == ['alpha.overview', 'beta.overview']
    assert s['cited'] == {'gone.sh': {'alpha.overview': 'sha256:' + '0' * 64}}


def test_an_editorial_accept_carries_matching_records_and_a_substantive_one_does_not(docs_dir):
    s = fixture_state(docs_dir)
    old = s['sections']['alpha.overview']['text_hash']
    s['cited'] = {'a.sh': {'alpha.overview': old}, 'b.sh': {'alpha.overview': 'sha256:' + '0' * 64}}
    text = guide_text().replace('Alpha uses', 'Alpha now uses')
    editorial = baseline.accept(s, text, ['alpha.overview'], False, None)
    new = editorial['sections']['alpha.overview']['text_hash']
    assert new != old
    assert editorial['cited'] == {'a.sh': {'alpha.overview': new}, 'b.sh': {'alpha.overview': 'sha256:' + '0' * 64}}
    substantive = baseline.accept(s, text, ['alpha.overview'], True, '2.1.902', {})
    assert substantive['cited'] == s['cited']


def test_known_names_a_repeated_unknown_id_once(docs_dir):
    with pytest.raises(state.SetupError) as err:
        baseline.known(fixture_state(docs_dir), ['beta.zzz', 'beta.zzz'])
    assert str(err.value) == 'unknown section IDs: beta.zzz'


def test_check_forward_names_a_repeated_id_once(docs_dir):
    s = baseline.advance(fixture_state(docs_dir), ['beta.overview'], '2.1.902', {'2.1.902'}, '2026-10-04')
    with pytest.raises(state.SetupError) as err:
        baseline.check_forward(s, ['beta.overview', 'beta.overview'], '2.1.901')
    assert str(err.value) == '2.1.901 is older than the checked release of beta.overview'


def test_accept_names_a_repeated_absent_id_once(docs_dir):
    without = guide_text().replace('<!-- cc: alpha.overview -->', '')
    with pytest.raises(state.SetupError) as err:
        baseline.accept(fixture_state(docs_dir), without, ['alpha.overview', 'alpha.overview'], False, None)
    assert str(err.value) == 'section IDs not in the guide: alpha.overview'


def test_advance_sets_checked_on_the_day_of_the_check(docs_dir):
    s = fixture_state(docs_dir)
    labels = {'2.1.900', '2.1.901', '2.1.902'}
    moved = baseline.advance(s, ['beta.overview'], '2.1.902', labels, '2026-10-04')
    assert moved['sections']['beta.overview']['checked'] == {'release': '2.1.902', 'date': '2026-10-04'}
    assert moved['sections']['beta.reference'] == s['sections']['beta.reference']
    with pytest.raises(state.SetupError) as err:
        baseline.advance(s, ['beta.overview'], '2.1.950', labels, '2026-10-04')
    assert str(err.value) == '2.1.950 is not a release in the newest cached changelog'
    with pytest.raises(state.SetupError) as err:
        baseline.advance(moved, ['beta.overview'], '2.1.901', labels, '2026-10-05')
    assert str(err.value) == '2.1.901 is older than the checked release of beta.overview'
    with pytest.raises(state.SetupError) as err:
        baseline.advance(s, ['beta.zzz'], '2.1.902', labels, '2026-10-04')
    assert str(err.value) == 'unknown section IDs: beta.zzz'


LABELS = {'2.1.900', '2.1.901', '2.1.902'}


def test_baseline_triaged_moves_the_cursor_and_adds_pending(docs_dir):
    s = fixture_state(docs_dir)
    s['pending'] = ['beta.reference']
    new = baseline.triaged(s, {'triaged_to': '2.1.902', 'pending': ['beta.overview', 'alpha.overview'],
                               'advances': []}, LABELS, '2026-12-20')
    assert new['triaged'] == {'release': '2.1.902', 'date': '2026-12-20'}
    # the held order stays, and new IDs follow in section order
    assert new['pending'] == ['beta.reference', 'alpha.overview', 'beta.overview']
    assert new['sections'] == s['sections'] and new['reference'] == s['reference']
    assert s['pending'] == ['beta.reference'] and s['triaged']['release'] == '2.1.900'
    again = baseline.triaged(new, {'triaged_to': '2.1.902', 'pending': ['alpha.overview', 'alpha.overview']},
                             LABELS, '2026-12-21')
    assert again['pending'] == new['pending'] and again['triaged'] == {'release': '2.1.902', 'date': '2026-12-21'}


def test_baseline_triaged_with_no_target_keeps_the_cursor_and_adds_pending(docs_dir):
    s = fixture_state(docs_dir)
    new = baseline.triaged(s, {'triaged_to': None, 'pending': ['beta.overview']}, LABELS, '2026-12-20')
    assert (new['triaged'], new['pending']) == (s['triaged'], ['beta.overview'])


def test_baseline_triaged_refuses_to_move_the_cursor_backwards(docs_dir):
    s = baseline.triaged(fixture_state(docs_dir), {'triaged_to': '2.1.902', 'pending': []}, LABELS, '2026-12-20')
    with pytest.raises(state.SetupError) as err:
        baseline.triaged(s, {'triaged_to': '2.1.901', 'pending': []}, LABELS, '2026-12-21')
    assert str(err.value) == '2.1.901 is older than the triage cursor 2.1.902'
    with pytest.raises(state.SetupError) as err:
        baseline.triaged(s, {'triaged_to': '2.1.950', 'pending': []}, LABELS, '2026-12-21')
    assert str(err.value) == '2.1.950 is not a release in the newest cached changelog'
    with pytest.raises(state.SetupError) as err:
        baseline.triaged(s, {'triaged_to': '2.1.902', 'pending': ['beta.zzz']}, LABELS, '2026-12-21')
    assert str(err.value) == 'unknown section IDs: beta.zzz'


def moving(docs_dir, *, reference='2.1.900', triaged='2.1.902', pending=(), checked=None):
    '''The fixture state at a triage cursor, with these sections pending and
    these sections' checked releases (section ID -> release).'''
    s = fixture_state(docs_dir)
    s['reference'] = {'release': reference, 'date': '2026-12-10'}
    s['triaged'] = {'release': triaged, 'date': '2026-12-20'}
    s['pending'] = list(pending)
    for sid, release in (checked or {}).items():
        s['sections'][sid]['checked'] = {'release': release, 'date': '2026-12-10'}
    return s


MOVE_DAY = '2027-01-09'
BETA_REFERENCE = ['beta.reference']


def test_a_move_sets_the_reference_and_advances_tracked_sections(docs_dir):
    s = moving(docs_dir)
    new = baseline.move(s, BETA_REFERENCE, '2.1.902', LABELS, MOVE_DAY, [])
    assert new['reference'] == {'release': '2.1.902', 'date': MOVE_DAY}
    for sid in ('alpha.overview', 'alpha.reference', 'beta.overview'):
        assert new['sections'][sid]['checked'] == {'release': '2.1.902', 'date': MOVE_DAY}
    assert new['sections']['beta.reference']['checked'] == s['sections']['beta.reference']['checked']
    assert (new['pending'], new['advances'], new['triaged']) == ([], [], s['triaged'])


def test_a_move_with_a_held_section_clears_the_cap(docs_dir):
    new = baseline.move(moving(docs_dir, pending=['alpha.overview']), [], '2.1.902', LABELS, MOVE_DAY, [])
    assert new['pending'] == ['alpha.overview']
    assert '1 section held below it' in guide.render_stamp(new, guide.held_sections(new, []))
    newer = [Release(label, []) for label in ('2.1.903', '2.1.902')]
    assert check.due_move(new, newer, 30, date(2027, 1, 10))['due'] is False
    assert check.due_move(new, newer, 30, date(2027, 2, 8))['due'] is True


def test_a_move_past_the_cursor_is_refused(docs_dir):
    with pytest.raises(state.SetupError, match='triage through 2.1.902 first'):
        baseline.move(moving(docs_dir, triaged='2.1.901'), [], '2.1.902', LABELS, MOVE_DAY, [])


def test_a_move_refuses_a_release_the_changelog_lacks_and_one_below_the_reference(docs_dir):
    s = moving(docs_dir, reference='2.1.901', triaged='2.1.950')
    with pytest.raises(state.SetupError, match='2.1.950 is not a release in the newest cached changelog'):
        baseline.move(s, [], '2.1.950', LABELS, MOVE_DAY, [])
    with pytest.raises(state.SetupError, match='2.1.900 is older than the reference release 2.1.901'):
        baseline.move(s, [], '2.1.900', LABELS, MOVE_DAY, [])


def test_a_move_to_the_reference_release_dates_the_move_and_keeps_the_release(docs_dir):
    new = baseline.move(moving(docs_dir, reference='2.1.901', checked={'alpha.overview': '2.1.901'}), [], '2.1.901',
                        LABELS, MOVE_DAY, [])
    assert new['reference'] == {'release': '2.1.901', 'date': MOVE_DAY}
    assert new['sections']['alpha.overview']['checked'] == {'release': '2.1.901', 'date': '2026-12-10'}  # already there
    assert new['sections']['alpha.reference']['checked'] == {'release': '2.1.901', 'date': MOVE_DAY}


def test_a_move_holds_every_hold_id_and_advances_the_rest(docs_dir):
    s = moving(docs_dir)
    new = baseline.move(s, [], '2.1.902', LABELS, MOVE_DAY, ['beta.overview', 'alpha.reference', 'beta.overview'])
    assert new['pending'] == ['alpha.reference', 'beta.overview']  # section order
    for sid in ('alpha.reference', 'beta.overview'):
        assert new['sections'][sid]['checked'] == s['sections'][sid]['checked']
    for sid in ('alpha.overview', 'beta.reference'):
        assert new['sections'][sid]['checked'] == {'release': '2.1.902', 'date': MOVE_DAY}
    assert guide.held_sections(new, []) == ['alpha.reference', 'beta.overview']


def test_a_move_refuses_a_hold_id_that_is_unknown_or_reference_only(docs_dir):
    s = moving(docs_dir)
    with pytest.raises(state.SetupError, match='unknown section IDs: beta.zzz'):
        baseline.move(s, [], '2.1.902', LABELS, MOVE_DAY, ['beta.zzz'])
    with pytest.raises(state.SetupError, match='beta.reference is reference only'):
        baseline.move(s, BETA_REFERENCE, '2.1.902', LABELS, MOVE_DAY, ['beta.reference'])


def test_a_move_keeps_a_pending_section_below_the_target_and_drops_one_at_it(docs_dir):
    s = moving(docs_dir, pending=['alpha.overview', 'beta.overview'], checked={'beta.overview': '2.1.902'})
    new = baseline.move(s, [], '2.1.902', LABELS, MOVE_DAY, [])
    assert new['pending'] == ['alpha.overview']
    assert new['sections']['alpha.overview']['checked'] == s['sections']['alpha.overview']['checked']
    assert new['sections']['beta.overview']['checked'] == s['sections']['beta.overview']['checked']
    assert s['pending'] == ['alpha.overview', 'beta.overview'] and s['reference']['release'] == '2.1.900'


def test_a_move_holds_a_section_that_is_already_pending_once_and_one_already_at_the_target(docs_dir):
    s = moving(docs_dir, pending=['alpha.overview'], checked={'beta.overview': '2.1.902'})
    new = baseline.move(s, [], '2.1.902', LABELS, MOVE_DAY, ['alpha.overview', 'beta.overview'])
    assert new['pending'] == ['alpha.overview', 'beta.overview']
    assert new['sections']['beta.overview']['checked'] == s['sections']['beta.overview']['checked']


def test_a_move_clears_the_advances_collected_so_far(docs_dir):
    s = moving(docs_dir)
    s['advances'] = [{'release': '2.1.901', 'item': 'B1', 'artifact': 'skills/a/SKILL.md', 'line': 'a new key'}]
    assert baseline.move(s, [], '2.1.902', LABELS, MOVE_DAY, [])['advances'] == []
    assert len(s['advances']) == 1


def test_a_move_keeps_the_advances_for_releases_newer_than_the_target(docs_dir):
    s = moving(docs_dir)
    old = {'release': '2.1.901', 'item': 'B1', 'artifact': 'skills/a/SKILL.md', 'line': 'a new key'}
    at = dict(old, release='2.1.902', item='B2')
    newer = dict(old, release='2.1.903', item='B3')
    s['advances'] = [old, at, newer]
    assert baseline.move(s, [], '2.1.902', LABELS, MOVE_DAY, [])['advances'] == [newer]


def test_a_move_leaves_a_section_already_past_the_target_alone(docs_dir):
    s = moving(docs_dir, checked={'alpha.overview': '2.1.902'})
    new = baseline.move(s, [], '2.1.901', LABELS, MOVE_DAY, [])
    assert new['sections']['alpha.overview']['checked'] == s['sections']['alpha.overview']['checked']
    assert new['sections']['beta.overview']['checked']['release'] == '2.1.901'


def test_audited_sets_audited_and_checked_for_the_groups_sections(docs_dir):
    s = fixture_state(docs_dir)
    done = baseline.audited(s, MANIFEST, 'alpha', '2.1.902', '2026-10-04')
    for sid in ('alpha.overview', 'alpha.reference'):
        assert done['sections'][sid]['audited'] == {'release': '2.1.902', 'date': '2026-10-04'}
        assert done['sections'][sid]['checked'] == {'release': '2.1.902', 'date': '2026-10-04'}
    assert done['sections']['beta.overview'] == s['sections']['beta.overview']
    with pytest.raises(state.SetupError) as err:
        baseline.audited(s, MANIFEST, 'gamma', '2.1.902', '2026-10-04')
    assert str(err.value) == 'unknown group gamma'


def test_audited_never_moves_checked_backwards(docs_dir):
    s = baseline.advance(fixture_state(docs_dir), ['alpha.reference'], '2.1.902', {'2.1.902'}, '2026-10-04')
    with pytest.raises(state.SetupError) as err:
        baseline.audited(s, MANIFEST, 'alpha', '2.1.901', '2026-10-05')
    assert str(err.value) == '2.1.901 is older than the checked release of alpha.reference'


def test_add_copies_the_groups_oldest_checked_and_audited_in_the_stamps_order(docs_dir):
    '''D4 and D1: by release, alpha's oldest checked is alpha.reference's; by
    date, its oldest audited is alpha.overview's. The other order would pick
    the other section, and beta's older values stay out.'''
    s = fixture_state(docs_dir)
    a = s['sections']
    a['alpha.overview']['checked'] = {'release': '2.1.901', 'date': '2026-09-01'}
    a['alpha.reference']['checked'] = {'release': '2.1.900', 'date': '2026-09-30'}
    a['alpha.overview']['audited'] = {'release': '2.1.901', 'date': '2026-09-10'}
    a['alpha.reference']['audited'] = {'release': '2.1.900', 'date': '2026-09-20'}
    before = copy.deepcopy(s)
    new = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.902', {})
    assert new['sections']['alpha.extra'] == {
        'checked': {'release': '2.1.900', 'date': '2026-09-30'}, 'changed': '2.1.902',
        'audited': {'release': '2.1.901', 'date': '2026-09-10'},
        'text_hash': section_hash(with_extra(guide_text()), 'alpha.extra')}
    assert list(new['sections']) == ['alpha.overview', 'alpha.reference', 'alpha.extra', 'beta.overview', 'beta.reference']
    assert {i: v for i, v in new['sections'].items() if i != 'alpha.extra'} == before['sections']
    assert {k: new[k] for k in ('format', 'groups', 'llms', 'cited')} == {k: before[k] for k in ('format', 'groups', 'llms', 'cited')}
    assert s == before
    assert guide.render_stamp(new, []) == guide.render_stamp(before, [])


def test_add_in_a_new_group_copies_the_files_oldest_and_stays_above_a_citer(docs_dir):
    '''Designer's calls 3 and 4: a group with no stored section copies the
    file's oldest; a citation written by hand before add is left STALE.'''
    s = fixture_state(docs_dir)
    s['sections']['alpha.overview']['checked'] = {'release': '2.1.902', 'date': '2026-10-01'}
    s['sections']['alpha.overview']['audited'] = {'release': '2.1.902', 'date': '2026-10-01'}
    new = baseline.add(s, state.parse_manifest(GAMMA_MANIFEST), GAMMA_GUIDE, ['gamma.overview'], '2.1.902',
                       {'gamma.overview': ['2.1.902']})
    assert new['sections']['gamma.overview'] == {
        'checked': {'release': '2.1.900', 'date': '2026-09-02'}, 'changed': '2.1.902.1',
        'audited': {'release': '2.1.900', 'date': '2026-09-02'},
        'text_hash': section_hash(GAMMA_GUIDE, 'gamma.overview')}
    assert list(new['sections'])[-1] == 'gamma.overview'


def test_add_keeps_an_entry_waiting_for_drop(docs_dir):
    '''Review Focus 1: a stored ID that the guide and the manifest lack keeps
    its values, after the guide-ordered entries.'''
    s = fixture_state(docs_dir)
    pending = copy.deepcopy(s['sections']['beta.reference'])
    items = list(s['sections'].items())
    s['sections'] = dict([items[0], ('gone.one', pending), *items[1:]])
    new = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.902', {})
    assert list(new['sections']) == ['alpha.overview', 'alpha.reference', 'alpha.extra', 'beta.overview',
                                     'beta.reference', 'gone.one']
    assert new['sections']['gone.one'] == pending


@pytest.mark.parametrize('ids, manifest_text, message', [
    (['alpha.nowhere'], EXTRA_MANIFEST, 'baseline add: not a guide anchor: alpha.nowhere'),
    (['alpha.extra'], MANIFEST_TOML, 'baseline add: in no manifest.toml group: alpha.extra'),
    (['alpha.extra', 'alpha.overview'], EXTRA_MANIFEST, 'baseline add: already in baseline.json: alpha.overview'),
])
def test_add_refuses_and_changes_nothing(docs_dir, ids, manifest_text, message):
    s = fixture_state(docs_dir)
    before = copy.deepcopy(s)
    with pytest.raises(state.SetupError) as err:
        baseline.add(s, state.parse_manifest(manifest_text), with_extra(guide_text()), ids, '2.1.902', {})
    assert str(err.value) == message
    assert s == before


@pytest.mark.parametrize('ids, manifest_text, message', [
    (['beta.gone', 'alpha.nowhere', 'beta.gone'], MANIFEST_TOML,
     'baseline add: not a guide anchor: beta.gone, alpha.nowhere'),
    (['gone.one'], MANIFEST_TOML, 'baseline add: not a guide anchor: gone.one'),
    (['alpha.overview', 'alpha.extra', 'alpha.extra'], MANIFEST_TOML,
     'baseline add: in no manifest.toml group: alpha.extra'),
    (['alpha.reference'], NO_REFERENCE, 'baseline add: in no manifest.toml group: alpha.reference'),
    (['beta.overview', 'alpha.overview', 'beta.overview'], EXTRA_MANIFEST,
     'baseline add: already in baseline.json: beta.overview, alpha.overview'),
])
def test_add_names_each_failing_id_once_in_argument_order_and_stops_at_the_first_failing_check(
        docs_dir, ids, manifest_text, message):
    '''`gone.one` is stored but in neither the guide nor the manifest, so it
    fails all three checks; `alpha.reference` in NO_REFERENCE fails the last
    two. Each case's message names only the first failing check.'''
    s = fixture_state(docs_dir)
    s['sections']['gone.one'] = copy.deepcopy(s['sections']['beta.reference'])
    before = copy.deepcopy(s)
    with pytest.raises(state.SetupError) as err:
        baseline.add(s, state.parse_manifest(manifest_text), with_extra(guide_text()), ids, '2.1.902', {})
    assert str(err.value) == message
    assert s == before


def test_add_copies_the_one_stored_section_of_its_group_not_the_files_oldest(docs_dir):
    s = fixture_state(docs_dir)
    del s['sections']['alpha.reference']
    s['sections']['alpha.overview']['checked'] = {'release': '2.1.905', 'date': '2026-10-02'}
    s['sections']['alpha.overview']['audited'] = {'release': '2.1.905', 'date': '2026-10-03'}
    new = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.906', {})
    assert new['sections']['alpha.extra']['checked'] == {'release': '2.1.905', 'date': '2026-10-02'}
    assert new['sections']['alpha.extra']['audited'] == {'release': '2.1.905', 'date': '2026-10-03'}


def test_add_in_a_new_group_takes_each_oldest_in_its_own_order_across_the_whole_file(docs_dir):
    '''The oldest checked and the oldest audited sit in different sections, and
    neither is the first or the last stored one.'''
    s = fixture_state(docs_dir)
    a = s['sections']
    a['alpha.overview']['checked'] = {'release': '2.1.901', 'date': '2026-09-01'}
    a['alpha.reference']['checked'] = {'release': '2.1.900', 'date': '2026-09-30'}
    a['alpha.overview']['audited'] = {'release': '2.1.901', 'date': '2026-09-10'}
    a['alpha.reference']['audited'] = {'release': '2.1.900', 'date': '2026-09-20'}
    for sid in ('beta.overview', 'beta.reference'):
        a[sid]['checked'] = {'release': '2.1.905', 'date': '2026-10-05'}
        a[sid]['audited'] = {'release': '2.1.905', 'date': '2026-10-05'}
    new = baseline.add(s, state.parse_manifest(GAMMA_MANIFEST), GAMMA_GUIDE, ['gamma.overview'], '2.1.906', {})
    assert new['sections']['gamma.overview']['checked'] == {'release': '2.1.900', 'date': '2026-09-30'}
    assert new['sections']['gamma.overview']['audited'] == {'release': '2.1.901', 'date': '2026-09-10'}


def test_add_of_two_sections_follows_the_guides_heading_order_not_the_arguments(docs_dir):
    s = fixture_state(docs_dir)
    manifest = state.parse_manifest(EXTRA_MANIFEST.replace('[[exclusion]]', GAMMA_GROUP))
    text = with_extra(GAMMA_GUIDE)
    new = baseline.add(s, manifest, text, ['gamma.overview', 'alpha.extra'], '2.1.902', {})
    assert list(new['sections']) == ['alpha.overview', 'alpha.reference', 'alpha.extra', 'beta.overview',
                                     'beta.reference', 'gamma.overview']
    for sid in ('alpha.extra', 'gamma.overview'):
        assert new['sections'][sid]['text_hash'] == section_hash(text, sid)
        assert new['sections'][sid]['changed'] == '2.1.902'


@pytest.mark.parametrize('text, manifest_text', [
    (with_extra(GAMMA_GUIDE), EXTRA_MANIFEST),  # the guide holds gamma.overview, the manifest lacks it
    (with_extra(guide_text()), EXTRA_MANIFEST.replace('[[exclusion]]', GAMMA_GROUP)),  # the reverse
])
def test_add_ignores_an_unrelated_section_that_the_guide_and_manifest_disagree_on(docs_dir, text, manifest_text):
    '''check_ids would refuse these; add judges only the IDs it is given.'''
    new = baseline.add(fixture_state(docs_dir), state.parse_manifest(manifest_text), text, ['alpha.extra'],
                       '2.1.902', {})
    assert list(new['sections']) == ['alpha.overview', 'alpha.reference', 'alpha.extra', 'beta.overview',
                                     'beta.reference']


def test_add_changed_stays_above_only_the_new_sections_own_citers(docs_dir):
    s = fixture_state(docs_dir)
    other = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.902',
                         {'alpha.overview': ['2.1.950'], 'beta.overview': ['2.1.903']})
    assert other['sections']['alpha.extra']['changed'] == '2.1.902'
    own = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.902',
                       {'alpha.extra': ['2.1.901', '2.1.950'], 'alpha.overview': ['2.1.960']})
    assert own['sections']['alpha.extra']['changed'] == '2.1.950.1'


def test_add_breaks_a_checked_tie_on_the_release_by_the_date(docs_dir):
    '''`checked` is by release, then date (spec :155). The two sections tie on
    release, and the first holds the later date, so a key that drops the date
    copies the first.'''
    s = fixture_state(docs_dir)
    s['sections']['alpha.overview']['checked'] = {'release': '2.1.900', 'date': '2026-09-30'}
    s['sections']['alpha.reference']['checked'] = {'release': '2.1.900', 'date': '2026-09-10'}
    new = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.902', {})
    assert new['sections']['alpha.extra']['checked'] == {'release': '2.1.900', 'date': '2026-09-10'}


def test_add_breaks_an_audited_tie_on_the_date_by_the_release(docs_dir):
    '''`audited` is by date, then release (spec :161). The two sections tie on
    date, and the first holds the newer release, so a key that drops the
    release copies the first.'''
    s = fixture_state(docs_dir)
    s['sections']['alpha.overview']['audited'] = {'release': '2.1.901', 'date': '2026-09-12'}
    s['sections']['alpha.reference']['audited'] = {'release': '2.1.900', 'date': '2026-09-12'}
    new = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.902', {})
    assert new['sections']['alpha.extra']['audited'] == {'release': '2.1.900', 'date': '2026-09-12'}


def test_add_in_a_new_group_leaves_every_groups_blocks_and_snapshot_alone(docs_dir):
    '''Spec :114: add does not touch any group's `blocks` or `snapshot`, and
    it opens no entry for a group that baseline.json lacks.'''
    s = fixture_state(docs_dir)
    before = copy.deepcopy(s)
    new = baseline.add(s, state.parse_manifest(GAMMA_MANIFEST), GAMMA_GUIDE, ['gamma.overview'], '2.1.902', {})
    assert new['groups'] == before['groups']
    assert list(new['groups']) == ['alpha', 'beta']


def test_add_returns_a_state_that_shares_no_value_with_its_input(docs_dir):
    s = fixture_state(docs_dir)
    before = copy.deepcopy(s)
    new = baseline.add(s, EXTRA, with_extra(guide_text()), ['alpha.extra'], '2.1.902', {})
    new['sections']['alpha.extra']['checked']['date'] = 'x'
    new['sections']['alpha.extra']['audited']['date'] = 'x'
    new['sections']['alpha.overview']['checked']['date'] = 'x'
    new['groups']['alpha']['blocks'].clear()
    new['llms'].append('x')
    assert s == before


def test_drop_removes_the_entry_and_the_id_from_cited_only(docs_dir):
    s = fixture_state(docs_dir)
    h = {sid: v['text_hash'] for sid, v in s['sections'].items()}
    s['cited'] = {'hooks/a.sh': {'beta.reference': h['beta.reference']},
                  'hooks/b.sh': {'beta.overview': h['beta.overview'], 'beta.reference': h['beta.reference']}}
    before = copy.deepcopy(s)
    new = baseline.drop(s, DROPPED, without_beta_reference(guide_text()), ['beta.reference'])
    assert new['sections'] == {i: v for i, v in before['sections'].items() if i != 'beta.reference'}
    assert new['cited'] == {'hooks/b.sh': {'beta.overview': h['beta.overview']}}
    assert {k: new[k] for k in ('format', 'groups', 'llms')} == {k: before[k] for k in ('format', 'groups', 'llms')}
    assert s == before


@pytest.mark.parametrize('guide_of, manifest, ids, message', [
    (guide_text, DROPPED, ['beta.reference'], 'baseline drop: still a guide anchor: beta.reference'),
    (lambda: without_beta_reference(guide_text()), MANIFEST, ['beta.reference'],
     'baseline drop: still in a manifest.toml group: beta.reference'),
    (guide_text, MANIFEST, ['gone.one'], 'unknown section IDs: gone.one'),
])
def test_drop_refuses_and_changes_nothing(docs_dir, guide_of, manifest, ids, message):
    s = fixture_state(docs_dir)
    before = copy.deepcopy(s)
    with pytest.raises(state.SetupError) as err:
        baseline.drop(s, manifest, guide_of(), ids)
    assert str(err.value) == message
    assert s == before


def test_drop_refuses_to_leave_no_section(docs_dir):
    s = fixture_state(docs_dir)
    s['sections'] = {'gone.one': s['sections']['beta.reference']}
    with pytest.raises(state.SetupError) as err:
        baseline.drop(s, MANIFEST, guide_text(), ['gone.one'])
    assert str(err.value) == 'baseline drop: would leave baseline.json with no section'


def stored_only(s, *ids):
    '''`s` holding only these sections, each a copy of beta.reference's entry.'''
    entry = s['sections']['beta.reference']
    s['sections'] = {sid: copy.deepcopy(entry) for sid in ids}


def test_drop_takes_an_id_out_of_the_one_file_that_cites_it_and_leaves_the_other_files_as_they_are(docs_dir):
    '''Spec :187-188. Every recorded hash differs from its section's current
    text_hash, as after an accept, so a drop that re-records a hash shows.'''
    s = fixture_state(docs_dir)
    s['cited'] = {'hooks/a.sh': {'beta.reference': OLD_HASH},
                  'hooks/b.sh': {'alpha.overview': OLD_HASH, 'beta.overview': OLD_HASH},
                  'hooks/c.sh': {'alpha.overview': OLD_HASH}}
    new = baseline.drop(s, DROPPED, without_beta_reference(guide_text()), ['beta.reference'])
    assert new['cited'] == {'hooks/b.sh': {'alpha.overview': OLD_HASH, 'beta.overview': OLD_HASH},
                            'hooks/c.sh': {'alpha.overview': OLD_HASH}}


@pytest.mark.parametrize('cited', [{}, {'hooks/a.sh': {'alpha.overview': OLD_HASH}}], ids=['no-file', 'other-ids-only'])
def test_drop_of_an_id_no_file_cites_still_drops_the_entry_and_leaves_cited_as_it_was(docs_dir, cited):
    s = fixture_state(docs_dir)
    s['cited'] = copy.deepcopy(cited)
    new = baseline.drop(s, DROPPED, without_beta_reference(guide_text()), ['beta.reference'])
    assert list(new['sections']) == ['alpha.overview', 'alpha.reference', 'beta.overview']
    assert new['cited'] == cited


def test_drop_of_several_ids_clears_each_from_sections_and_cited_in_one_run(docs_dir):
    s = fixture_state(docs_dir)
    s['sections'] = {sid: s['sections'][sid]  # an order that no sort restores
                     for sid in ('alpha.reference', 'beta.overview', 'alpha.overview', 'beta.reference')}
    s['cited'] = {'hooks/both.sh': {'beta.overview': OLD_HASH, 'beta.reference': OLD_HASH},
                  'hooks/first.sh': {'beta.overview': OLD_HASH},
                  'hooks/keeps.sh': {'alpha.reference': OLD_HASH, 'beta.reference': OLD_HASH},
                  'hooks/last.sh': {'beta.reference': OLD_HASH},
                  'hooks/other.sh': {'alpha.overview': OLD_HASH}}
    before = copy.deepcopy(s)
    new = baseline.drop(s, state.parse_manifest(NO_BETA_MANIFEST), NO_BETA_GUIDE, ['beta.reference', 'beta.overview'])
    assert list(new['sections']) == ['alpha.reference', 'alpha.overview']
    assert new['sections'] == {i: before['sections'][i] for i in ('alpha.overview', 'alpha.reference')}
    assert new['cited'] == {'hooks/keeps.sh': {'alpha.reference': OLD_HASH},
                            'hooks/other.sh': {'alpha.overview': OLD_HASH}}


def test_drop_leaves_a_groups_entry_in_place_when_its_last_section_goes(docs_dir):
    '''Spec :114, :118 and :195 (designer's call 9): manifest.toml cannot hold
    a group with no sections, so the group has left it. drop still touches no
    group's `blocks` or `snapshot`.'''
    s = fixture_state(docs_dir)
    before = copy.deepcopy(s)
    assert before['groups']['beta']['blocks'] and before['groups']['beta']['snapshot']
    new = baseline.drop(s, state.parse_manifest(NO_BETA_MANIFEST), NO_BETA_GUIDE, ['beta.overview', 'beta.reference'])
    assert list(new['sections']) == ['alpha.overview', 'alpha.reference']
    assert new['groups'] == before['groups']
    assert list(new['groups']) == ['alpha', 'beta']
    assert {k: new[k] for k in ('format', 'llms', 'cited')} == {k: before[k] for k in ('format', 'llms', 'cited')}


@pytest.mark.parametrize('ids, guide_of, manifest, message', [
    (['beta.overview', 'alpha.overview', 'beta.overview'], guide_text, MANIFEST,
     'baseline drop: still a guide anchor: beta.overview, alpha.overview'),
    (['beta.reference', 'alpha.reference'], lambda: without_beta_reference(guide_text()),
     state.parse_manifest(NO_REFERENCE), 'baseline drop: still a guide anchor: alpha.reference'),
    (['beta.reference', 'beta.overview', 'beta.reference'], lambda: NO_BETA_GUIDE, MANIFEST,
     'baseline drop: still in a manifest.toml group: beta.reference, beta.overview'),
    (['nowhere.two', 'beta.reference', 'nowhere.one'], lambda: NO_BETA_GUIDE, MANIFEST,
     'baseline drop: still in a manifest.toml group: beta.reference'),
    (['zeta.none', 'gone.one', 'alpha.none', 'zeta.none'], guide_text, MANIFEST,
     'unknown section IDs: zeta.none, alpha.none'),
], ids=['anchors-in-argument-order', 'anchor-beside-group-id', 'groups-in-argument-order', 'group-beside-unknown',
        'unknown-once'])
def test_drop_names_each_failing_id_once_in_argument_order_and_stops_at_the_first_failing_check(
        docs_dir, ids, guide_of, manifest, message):
    '''`gone.one` is stored but in neither the guide nor the manifest, so it
    passes the first two checks and the third. Each case's message names only
    the first failing check.'''
    s = fixture_state(docs_dir)
    s['sections']['gone.one'] = copy.deepcopy(s['sections']['beta.reference'])
    before = copy.deepcopy(s)
    with pytest.raises(state.SetupError) as err:
        baseline.drop(s, manifest, guide_of(), ids)
    assert str(err.value) == message
    assert s == before


@pytest.mark.parametrize('stored, ids, message', [
    (['gone.one', 'gone.two'], ['gone.one', 'gone.two'], 'baseline drop: would leave baseline.json with no section'),
    (['gone.one', 'gone.two'], ['gone.two', 'gone.one', 'gone.two'],
     'baseline drop: would leave baseline.json with no section'),
    (['gone.one'], ['gone.one', 'nowhere'], 'unknown section IDs: nowhere'),
    (['gone.one', 'gone.two'], ['gone.one', 'gone.one'], None),
    (['gone.one', 'gone.two'], ['gone.one'], None),
], ids=['all-stored', 'all-stored-repeated', 'unknown-before-empty', 'a-repeated-id-leaves-one', 'one-of-two'])
def test_drop_refuses_only_a_run_that_would_leave_no_section(docs_dir, stored, ids, message):
    s = fixture_state(docs_dir)
    stored_only(s, *stored)
    before = copy.deepcopy(s)
    if message is None:
        assert list(baseline.drop(s, MANIFEST, guide_text(), ids)['sections']) == [i for i in stored if i not in ids]
    else:
        with pytest.raises(state.SetupError) as err:
            baseline.drop(s, MANIFEST, guide_text(), ids)
        assert str(err.value) == message
    assert s == before


@pytest.mark.parametrize('text, manifest_text', [
    (without_beta_reference(GAMMA_GUIDE), DROPPED_MANIFEST),  # the guide holds gamma.overview, the manifest lacks it
    (without_beta_reference(guide_text()), DROPPED_MANIFEST.replace('[[exclusion]]', GAMMA_GROUP)),  # the reverse
], ids=['guide-only', 'manifest-only'])
def test_drop_ignores_an_unrelated_section_that_the_guide_and_manifest_disagree_on(docs_dir, text, manifest_text):
    '''check_ids would refuse these; drop judges only the IDs it is given.'''
    new = baseline.drop(fixture_state(docs_dir), state.parse_manifest(manifest_text), text, ['beta.reference'])
    assert list(new['sections']) == ['alpha.overview', 'alpha.reference', 'beta.overview']


def test_drop_returns_a_state_that_shares_no_value_with_its_input(docs_dir):
    s = fixture_state(docs_dir)
    s['cited'] = {'hooks/b.sh': {'beta.overview': OLD_HASH, 'beta.reference': OLD_HASH}}
    before = copy.deepcopy(s)
    new = baseline.drop(s, DROPPED, without_beta_reference(guide_text()), ['beta.reference'])
    new['sections']['alpha.overview']['checked']['date'] = 'x'
    new['sections']['beta.overview']['audited']['date'] = 'x'
    new['cited']['hooks/b.sh']['beta.overview'] = 'x'
    new['groups']['alpha']['blocks'].clear()
    new['groups']['beta']['snapshot'].clear()
    new['llms'].append('x')
    assert s == before


def latest_from(tmp_path, **edits):
    folder = tmp_path / 'latest'
    write_tree(folder, {**DOCS, **edits})
    return folder


def test_a_full_rebaseline_rehashes_drops_deselected_and_refreshes_llms(tmp_path, docs_dir):
    s = fixture_state(docs_dir)
    s['groups']['alpha']['blocks']['env-vars'][blocks.key_hash(ENV)] = '0' * 16
    latest = latest_from(tmp_path, **{
        'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches'),
        'llms.txt': DOCS['llms.txt'] + '- [New](https://code.claude.com/docs/en/new-page.md): New.\n'})
    new, pages, notes = baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', [], latest, '2.1.902')
    fresh = fixture_state(latest)
    assert new['groups']['alpha']['blocks'] == fresh['groups']['alpha']['blocks']
    tools = blocks.key_hash('Tools')
    assert new['groups']['alpha']['blocks']['tools'][tools] != s['groups']['alpha']['blocks']['tools'][tools]
    assert new['groups']['alpha']['snapshot'] == {'tools': '2.1.902', 'env-vars': '2.1.902'}
    assert new['groups']['beta'] == s['groups']['beta']
    assert (pages, notes) == (['tools', 'env-vars'], [])
    assert new['llms'] == ['env-vars', 'events', 'new-page', 'plugins/components', 'tools']


def test_a_bare_page_ref_rebaselines_that_whole_page_and_refreshes_llms(tmp_path, docs_dir):
    '''A listed run may name a whole page, so its two changed blocks need no
    listing. Like every run it refreshes the llms.txt slugs; unlike a full
    run it keeps a page the group no longer maps.'''
    s = fixture_state(docs_dir)
    s['groups']['alpha']['blocks']['retired'] = {blocks.key_hash('Retired'): '1' * 16}
    tools = DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches').replace('Runs fast.', 'Runs faster.')
    latest = latest_from(tmp_path, **{
        'tools.md': tools,
        'llms.txt': DOCS['llms.txt'] + '- [New](https://code.claude.com/docs/en/new-page.md): New.\n'})
    new, pages, notes = baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', ['tools'], latest, '2.1.902')
    old, alpha = s['groups']['alpha'], new['groups']['alpha']
    assert alpha['blocks']['tools'] == fixture_state(latest)['groups']['alpha']['blocks']['tools']
    assert alpha['blocks']['tools'] != old['blocks']['tools']
    assert (alpha['blocks']['env-vars'], alpha['blocks']['retired']) == (old['blocks']['env-vars'],
                                                                          old['blocks']['retired'])
    assert alpha['snapshot'] == {'tools': '2.1.902', 'env-vars': '2.1.900'}
    assert (pages, notes) == (['tools'], [])
    assert new['llms'] == ['env-vars', 'events', 'new-page', 'plugins/components', 'tools']


@pytest.mark.parametrize('group, refs, fetched, message', [
    ('gamma', [], True, 'unknown group gamma'),
    ('alpha', ['nowhere'], True, 'nowhere is neither mapped to nor baselined in alpha'),
    ('alpha', [], False, '{llms}: no latest fetch; run check first'),
])
def test_rebaseline_refuses_an_unknown_group_or_page_and_a_missing_fetch(tmp_path, docs_dir, group, refs,
                                                                         fetched, message):
    latest = latest_from(tmp_path)
    if not fetched:
        (latest / 'llms.txt').unlink()
    with pytest.raises(state.SetupError) as err:
        baseline.rebaseline(fixture_state(docs_dir), MANIFEST, guide_text(), group, refs, latest, '2.1.902')
    assert str(err.value) == message.format(llms=latest / 'llms.txt')


def test_a_listed_rebaseline_touches_only_listed_blocks_and_refuses_other_changes(tmp_path, docs_dir):
    s = fixture_state(docs_dir)
    # `--slow` is a new selected row the run does not list, so it stays out.
    faster = DOCS['tools.md'].replace('Runs fast.', 'Runs faster.') + '| `--slow` | Runs slow. |\n'
    latest = latest_from(tmp_path, **{'tools.md': faster})
    row = 'Tools › Options › `--fast`'
    new, pages, _ = baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', ['tools › ' + row], latest, '2.1.902')
    old_tools, new_tools = s['groups']['alpha']['blocks']['tools'], new['groups']['alpha']['blocks']['tools']
    row_hash, tools = hashed(row, 'Tools')
    assert new_tools[row_hash] != old_tools[row_hash]
    assert new_tools[tools] == old_tools[tools]
    assert list(new_tools) == list(old_tools)
    assert pages == ['tools']
    assert new['groups']['alpha']['snapshot']['tools'] == '2.1.902'
    # An unlisted baselined block that also changed would leave the snapshot
    # pointer naming text that is not baselined (R2.3), so the run refuses.
    latest = latest_from(tmp_path, **{'tools.md': faster.replace('runs alpha jobs', 'runs alpha batches')})
    with pytest.raises(state.SetupError) as err:
        baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', ['tools › ' + row], latest, '2.1.902')
    assert str(err.value) == ('tools: also changed or gone since the baseline: tools › Tools;'
                              ' list them too, or rebaseline the whole page')


def test_an_empty_key_ref_rebaselines_that_block_not_its_page(tmp_path, docs_dir):
    '''Check prints a block keyed '' (a bare `#` heading) as `page + SEP`; that
    ref names the block, so the refusal for other changed blocks still runs.'''
    s = fixture_state(docs_dir)
    row = 'Tools › Options › `--fast`'
    faster = DOCS['tools.md'].replace('Runs fast.', 'Runs faster.') + '\n#\n\nBare.\n'
    latest = latest_from(tmp_path, **{'tools.md': faster})
    bare = 'tools' + baseline.SEP
    with pytest.raises(state.SetupError) as err:
        baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', [bare], latest, '2.1.902')
    assert str(err.value) == ('tools: also changed or gone since the baseline: tools › ' + row + ';'
                              ' list them too, or rebaseline the whole page')
    new, pages, _ = baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', [bare, 'tools › ' + row], latest,
                                        '2.1.902')
    assert pages == ['tools']
    assert blocks.key_hash('') in new['groups']['alpha']['blocks']['tools']


def test_a_listed_rebaseline_takes_checks_refs_for_blocks_gone_from_the_page(tmp_path, docs_dir):
    '''A block gone from the page is listed as check names it: by the key
    read back from its snapshot, or by its key hash when there is none. The
    refusal names an unlisted gone block the same way.'''
    s = fixture_state(docs_dir)
    latest = latest_from(tmp_path, **{'tools.md': DOCS['tools.md'].replace('## Options', '## Flags')})
    options, row = 'Tools › Options', 'Tools › Options › `--fast`'
    for snapshot, name in ((fixture_snapshot, options), (state.no_snapshot, blocks.key_hash(options))):
        with pytest.raises(state.SetupError) as err:
            baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', ['tools › ' + row], latest, '2.1.902',
                                snapshot=snapshot)
        assert str(err.value) == (f'tools: also changed or gone since the baseline: tools › {name};'
                                  ' list them too, or rebaseline the whole page')
    refs = ['tools › ' + row, 'tools › ' + blocks.key_hash(options)]
    new, pages, _ = baseline.rebaseline(s, MANIFEST, guide_text(), 'alpha', refs, latest, '2.1.902')
    assert list(new['groups']['alpha']['blocks']['tools']) == hashed('Tools')
    assert pages == ['tools']


def test_rebaseline_keeps_a_missing_page_and_drops_an_unmapped_one(tmp_path, docs_dir):
    s = fixture_state(docs_dir)
    s['groups']['beta']['blocks']['retired'] = {blocks.key_hash('Retired'): '1' * 16}
    latest = latest_from(tmp_path)
    (latest / 'events.md').unlink()
    new, pages, notes = baseline.rebaseline(s, MANIFEST, guide_text(), 'beta', [], latest, '2.1.902')
    assert new['groups']['beta']['blocks']['events'] == s['groups']['beta']['blocks']['events']
    assert 'retired' not in new['groups']['beta']['blocks']
    assert pages == ['env-vars', 'platform:pricing']
    assert notes == ['events: missing page; kept its entries. Drop or remap it in manifest.toml first',
                     'retired: no longer mapped to beta; dropped its baselined blocks']


def test_a_listed_ref_to_an_unmapped_page_drops_the_page_or_only_its_listed_blocks(tmp_path, docs_dir):
    s = fixture_state(docs_dir)
    retired, kept = hashed('Retired', 'Retired › Kept')
    s['groups']['beta']['blocks']['retired'] = {retired: '1' * 16, kept: '2' * 16}
    s['groups']['beta']['snapshot']['retired'] = '2.1.900'
    latest = latest_from(tmp_path)
    new, pages, notes = baseline.rebaseline(s, MANIFEST, guide_text(), 'beta', ['retired › Retired'], latest,
                                            '2.1.902')
    assert new['groups']['beta']['blocks']['retired'] == {kept: '2' * 16}
    assert new['groups']['beta']['snapshot']['retired'] == '2.1.900'
    assert (pages, notes) == ([], ['retired: no longer mapped to beta; dropped the listed blocks'])
    new, pages, notes = baseline.rebaseline(s, MANIFEST, guide_text(), 'beta', ['retired'], latest, '2.1.902')
    assert ('retired' in new['groups']['beta']['blocks'], 'retired' in new['groups']['beta']['snapshot']) == (
        False, False)
    assert (pages, notes) == ([], ['retired: no longer mapped to beta; dropped its baselined blocks'])


MDX_RELEASE = '2.1.901'
ALPHA_TERMS = set().union(*state.group_terms(MANIFEST, guide_text())['alpha'].values())


def legacy(text, mark):
    '''A page's selected alpha blocks as the parser before R3.2's MDX
    rewrite stored them.'''
    cut = {b.key: b.text for b in blocks.cut_page(text, rewrite_mdx=False)}
    return {blocks.key_hash(k): blocks.block_hash(cut[k]) for k in blocks.select(cut, mark, ALPHA_TERMS)}


def mdx_snapshot(page, release):
    '''The 2.1.901 snapshot holds MDX_PAGE for every page; other releases
    hold the Markdown fixture docs.'''
    return MDX_PAGE if release == MDX_RELEASE else fixture_snapshot(page, release)


def mdx_state(docs_dir):
    '''The fixture baseline with alpha's two pages baselined by the old
    parser from an MDX snapshot.'''
    s = fixture_state(docs_dir)
    s['groups']['alpha']['blocks'] = {'tools': legacy(MDX_PAGE, 'all'), 'env-vars': legacy(MDX_PAGE, 'terms')}
    s['groups']['alpha']['snapshot'] = {'tools': MDX_RELEASE, 'env-vars': MDX_RELEASE}
    return s


def rewritten_hashes(*keys):
    found = blocks.page_blocks(MDX_PAGE)
    return {blocks.key_hash(k): blocks.block_hash(found[k]) for k in keys}


def test_rehash_rederives_mdx_snapshots_and_keeps_which_blocks_are_baselined(docs_dir):
    '''A block whose key both parses give keeps its membership. A block cut
    at a rewritten HTML heading joins when it is selected and the old block
    holding its first line was baselined. A key only the old parse gave
    leaves (owner, 2026-10-20).'''
    s = mdx_state(docs_dir)
    assert list(s['groups']['alpha']['blocks']['tools']) == hashed(
        '(intro)', 'Widgets', 'Widgets › Platforms', 'Widgets › Platforms › `max`')
    new, notes = baseline.rehash(s, MANIFEST, guide_text(), mdx_snapshot)
    alpha = new['groups']['alpha']['blocks']
    assert alpha['tools'] == baseline.select_blocks(MDX_PAGE, 'all', ALPHA_TERMS)
    assert list(alpha['tools']) == hashed(*blocks.page_blocks(MDX_PAGE))
    assert alpha['env-vars'] == rewritten_hashes('Widgets', 'Widgets › Set up widgets', 'Widgets › Platforms')
    assert list(alpha['env-vars']) == hashed('Widgets', 'Widgets › Set up widgets', 'Widgets › Platforms')
    assert new['groups']['alpha']['snapshot'] == s['groups']['alpha']['snapshot']
    assert new['groups']['beta'] == s['groups']['beta']
    assert (new['sections'], new['llms']) == (s['sections'], s['llms'])
    assert notes == ['tools in alpha: 3 block(s) added at rewritten headings, 2 block(s) gone after the rewrite',
                     'env-vars in alpha: 1 block(s) added at rewritten headings, 0 block(s) gone after the rewrite']


def test_rehash_leaves_a_split_off_block_out_when_its_host_was_not_baselined(docs_dir):
    '''A selected block the baseline lacks is a pending `new` finding; the
    blocks the rewrite cuts out of it stay pending too.'''
    s = mdx_state(docs_dir)
    del s['groups']['alpha']['blocks']['tools'][blocks.key_hash('Widgets')]
    new, _ = baseline.rehash(s, MANIFEST, guide_text(), mdx_snapshot)
    limits = 'Widgets › Platforms › Widget limits'
    assert list(new['groups']['alpha']['blocks']['tools']) == hashed('Widgets › Platforms', limits, f'{limits} › `max`')


def test_rehash_changes_nothing_on_markdown_snapshots_or_on_a_second_run(docs_dir):
    s = fixture_state(docs_dir)
    assert baseline.rehash(s, MANIFEST, guide_text(), fixture_snapshot) == (s, [])
    once, _ = baseline.rehash(mdx_state(docs_dir), MANIFEST, guide_text(), mdx_snapshot)
    assert baseline.rehash(once, MANIFEST, guide_text(), mdx_snapshot) == (once, [])


def test_rehash_refuses_a_hash_neither_parse_gives_and_a_missing_snapshot(docs_dir):
    s = mdx_state(docs_dir)
    s['groups']['alpha']['blocks']['tools'][blocks.key_hash('Widgets')] = '0' * 16
    with pytest.raises(state.SetupError) as err:
        baseline.rehash(s, MANIFEST, guide_text(), mdx_snapshot)
    assert str(err.value) == ('tools in alpha (2.1.901 snapshot): 1 baselined block(s) match neither parse of the'
                              ' snapshot; rebaseline the page instead')
    with pytest.raises(state.SetupError) as err:
        baseline.rehash(mdx_state(docs_dir), MANIFEST, guide_text(), state.no_snapshot)
    assert str(err.value) == 'tools in alpha: no 2.1.901 snapshot to re-derive its blocks from'


def test_stamp_regenerates_only_the_region(docs_dir):
    s = fixture_state(docs_dir)
    s['reference'] = {'release': '2.1.901', 'date': '2026-09-20'}
    stamped = baseline.stamp(guide_text(), s, [])
    held = guide.held_sections(s, [])
    assert held == GUIDE_IDS
    assert guide.stamp_content(stamped) == guide.render_stamp(s, held)
    assert stamped == guide_text(guide.render_stamp(s, held))


def test_stamp_writes_the_labels_of_the_reference_only_sections_and_no_others(docs_dir):
    s = fixture_state(docs_dir)
    stamped = baseline.stamp(guide_text(), s, ['beta.overview'])
    label = guide.reference_label(s['sections']['beta.overview']['checked'])
    assert stamped == guide.with_labels(guide_text(), {'beta.overview': label})
    assert label in stamped and stamped.count('Reference only') == 1
    assert baseline.stamp(stamped, s, ['beta.overview']) == stamped
    assert baseline.stamp(stamped, s, []) == guide_text()


def test_cite_stamps_the_highest_changed_and_changes_nothing_else(docs_dir):
    '''R7 cite: versions compare as tuples, so 2.1.900.1 outranks 2.1.900.'''
    s = fixture_state(docs_dir)
    text = '#!/bin/sh\n# A gate.\n# cc-guide: alpha.reference alpha.overview @2.1.219\nexit 0\n'
    assert baseline.cite('hooks/gate.sh', text, s) == (text.replace('@2.1.219', '@2.1.900'), '2.1.900')
    s['sections']['alpha.reference']['changed'] = '2.1.900.1'
    assert baseline.cite('hooks/gate.sh', text, s)[1] == '2.1.900.1'


def test_cite_refuses_a_file_it_cannot_stamp(docs_dir):
    s = fixture_state(docs_dir)
    for text, message in [('exit 0\n', 'hooks/gate.sh: carries no citation'),
                          ('# cc-guide: gamma.overview @2.1.219\n', 'hooks/gate.sh: unknown section IDs: gamma.overview'),
                          ('exit 0\n# cc-guide: alpha.overview @2.1.219\n',
                           'hooks/gate.sh:2: a citation goes on a line before the first line of code (R4.1)')]:
        with pytest.raises(state.SetupError) as err:
            baseline.cite('hooks/gate.sh', text, s)
        assert str(err.value) == message


def test_baseline_triaged_stores_each_advances_line_once(docs_dir):
    one = {'release': '2.1.902', 'item': '2.1.902#2', 'artifact': 'hooks/gate.sh', 'line': 'drop the workaround'}
    # the same item and artifact with other words is the same line
    again = one | {'line': 'other words'}
    other = one | {'artifact': 'agents/beta.md'}
    s = fixture_state(docs_dir)
    new = baseline.triaged(s, {'triaged_to': '2.1.902', 'pending': [], 'advances': [one, again]}, LABELS, '2026-12-20')
    assert new['advances'] == [one] and s['advances'] == []
    later = baseline.triaged(new, {'triaged_to': '2.1.902', 'pending': [], 'advances': [again, other]}, LABELS,
                             '2026-12-21')
    assert later['advances'] == [one, other]
    # an ADVANCES line never moves the pin
    assert (later['reference'], later['sections']) == (s['reference'], s['sections'])
    assert state.parse_baseline(state.dump_baseline(later))['advances'] == [one, other]
