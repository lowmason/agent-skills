'''Tests for settle.py and `cli.py settle`: triage's completeness and
fail-safe rules, the discard rule for verify, audit and files, and the
bookkeeping each prints (drift spec R8.4-R8.8, R11.5). The report
grammar's tests are in test_report_grammar.py.'''
import json
import shlex
from datetime import datetime, timezone

import pytest

import baseline
import cli
import packets
import report_grammar
import settle
import state
from cc_fixtures import (CHANGELOG_TEXT, DOCS, FIXTURE_CONFORMANCE, FIXTURE_RELEASE, GUIDE_PATH, MANIFEST_TOML,  # noqa: F401
                         docs_dir, fixture_repo, fixture_state, git, guide_text, isolated_home, prime_cache, write_tree)
from lint import CLI

NOW = datetime(2026, 10, 4, 12, 0, tzinfo=timezone.utc)
CONFORMANCE = 'uv run --with pyyaml python build/check_conformance.py'
TAIL = [f'  {CLI} baseline stamp', f'  {CLI} lint', f'  {CONFORMANCE}']
CITER = '#!/bin/sh\n' + '#' + ' cc-guide: alpha.overview @2.1.899\nexit 0\n'
# A new events.md block that names both beta sections' terms.
RETRY = '## Retry\n\nA retry resends `BETA_ENV` with each `BetaEvent`.\n'


@pytest.fixture
def world(tmp_path, docs_dir, isolated_home, monkeypatch):
    '''A committed fixture repo, which settle compares a files packet's copy
    with, and a cache at the default path under the isolated HOME, so
    settle's commands name no --cache (CX-1).'''
    repo = fixture_repo(tmp_path / 'repo', {GUIDE_PATH: guide_text(), state.MANIFEST: MANIFEST_TOML,
                                            state.CONFORMANCE: FIXTURE_CONFORMANCE,
                                            state.BASELINE: state.dump_baseline(fixture_state(docs_dir)),
                                            'hooks/gate.sh': CITER})
    monkeypatch.setattr(settle, 'REPO', repo)
    cache = state.default_cache()
    write_tree(state.snapshot_docs(cache, FIXTURE_RELEASE), DOCS)
    prime_cache(cache, docs_dir)
    return repo, cache


def load(world):
    return packets.load(state.Source(world[0]), world[1], NOW)


def latest(world, files):
    write_tree(state.latest_docs(world[1]), files)


def settled(folder, *rows):
    (folder / packets.REPORT).write_text('\n'.join(rows) + '\n')
    return settle.settle(folder)


def triage(world, tmp_path, through=None):
    return packets.triage(load(world), tmp_path / 'p', through, blocks=True)


def triaged(out):
    return f'  {CLI} baseline triaged --from {out}'


def test_a_complete_triage_moves_the_cursor_and_rebaselines_the_block(world, tmp_path):
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    result = settled(out, report_grammar.TRIAGE_ROW,
                     'B1 | NOISE | - | - | - | "runs alpha batches" | a wording change; the guide claims nothing here',
                     '2.1.901 | none', '2.1.902 | none')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 1 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 0 unparseable line(s); '
        '0 left out',
        'then, in this order (R8.8):',
        f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902",
        triaged(out),
        *TAIL]
    assert result.clean
    assert json.loads((out / packets.SETTLED).read_text()) == {
        'mode': 'triage', 'triaged_to': '2.1.902', 'pending': [], 'reference_only': [],
        'cleared': ['alpha.overview', 'alpha.reference', 'beta.overview', 'beta.reference'], 'held': [],
        'advances': [], 'rows': {}}


def test_a_report_handed_back_indented_settles_as_written(world, tmp_path):
    '''The Agent tool hands a report back with every line indented. Saved
    unchanged, as the skill says, it settles the same.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    rows = ['B1 | NOISE | - | - | - | "runs alpha batches" | a wording change', '2.1.901 | none', '2.1.902 | none']
    assert settled(out, *(f'  {r}' for r in rows)) == settled(out, *rows)
    out = review(world, tmp_path / 'r')
    rows = [GOOD, 'B | 2.1.901 | adds ALPHA_ENV | changelog.md:14', 'C | an omission']
    assert settled(out, *(f'  {r}' for r in rows)) == settled(out, *rows)


def test_an_omitted_block_and_a_missing_coverage_line_are_pending_as_unsure(world, tmp_path):
    '''R8.4 step 4: silence never counts as NOISE.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    result = settled(out, '2.1.901 | none')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 0 item(s) answered, 1 of 2 release(s) covered; 0 quote(s) not found; 0 unparseable line(s); '
        '2 left out',
        'UNSURE or TOUCHES alpha.overview: B1: no row',
        'UNSURE or TOUCHES beta.overview: 2.1.902: no coverage line',
        'pending for the move: alpha.overview beta.overview',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    assert not result.clean
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['triaged_to'], saved['pending'], saved['rows']) == ('2.1.902', ['alpha.overview', 'beta.overview'], {
        'alpha.overview': ['B1, block tools › Tools: no row'],
        'beta.overview': ['2.1.902: no coverage line; its bullets that hint at it: "Changed how `BETA_ENV` is read"']})


def test_a_failed_quote_makes_noise_unsure_and_is_listed_on_touches(world, tmp_path):
    '''R8.4 step 5: a row whose quote fails becomes UNSURE, handled as
    TOUCHES, so triage fails safe.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    noise = 'B1 | NOISE | - | - | - | "runs alpha quickly" | wording'
    touches = '2.1.902#1 | TOUCHES | beta.overview | 31 | "| `BETA_ENV` | off |" | "how `BETA_ENV` is read" | moved'
    result = settled(out, noise, touches, '2.1.901 | none', '2.1.902 | beta.overview')
    assert result.lines[1:6] == [
        'report: 2 item(s) answered, 2 of 2 release(s) covered; 2 quote(s) not found; 0 unparseable line(s); '
        '0 left out',
        f'  quote not found, NOISE becomes UNSURE: {noise}',
        f'  quote not found, TOUCHES becomes UNSURE: {touches}',
        "UNSURE or TOUCHES alpha.overview: B1: its NOISE row's source quote was not found",
        'UNSURE or TOUCHES beta.overview: 2.1.902#1: TOUCHES, quote not found; '
        '2.1.902: its coverage line names it']
    assert not result.clean


def test_an_unparseable_row_is_listed_and_a_bullets_falls_back_to_its_hints(world, tmp_path):
    out = triage(world, tmp_path)
    rows = ['B9 | TOUCHES | alpha.overview | 14 | "g" | "s" | no such item',
            '2.1.901#1 | TOUCHES | gamma.overview | 1 | "g" | "s" | no such section',
            '2.1.902#2 | NOISE | - | - | - | "Fixed a crash" |']
    result = settled(out, *rows, '2.1.901 | alpha.reference', '2.1.902 | none')
    assert result.lines[1:5] == [
        'report: 0 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 3 unparseable line(s); '
        '0 left out', *(f'  unparseable row: {r}' for r in rows)]
    assert 'UNSURE or TOUCHES alpha.reference: 2.1.901#1: its row does not parse; 2.1.901: its coverage line names it' \
        in result.lines


def test_a_release_no_coverage_line_and_no_hint_reaches_is_an_owner_item_that_caps_the_cursor(world, tmp_path):
    changelog = DOCS['changelog.md'].replace(
        '<Update label="2.1.902"', '<Update label="2.1.903" description="October 3, 2026">\n'
        '  * Fixed a typo\n</Update>\n\n<Update label="2.1.902"')
    latest(world, {'changelog.md': changelog})
    out = triage(world, tmp_path)
    result = settled(out, '2.1.901 | none', '2.1.902 | none')
    assert "owner: 2.1.903: no coverage line, and its bullets hit no section's terms" in result.lines
    assert triaged(out) in result.lines
    assert json.loads((out / packets.SETTLED).read_text())['triaged_to'] == '2.1.902'


def test_the_first_release_range_settles_the_block_findings(world, tmp_path):
    '''R8.4's split: block findings ride in the oldest range, so a block
    resolved there is rebaselined, and the cursor moves only to the range's
    end.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path, '2.1.901')
    result = settled(out, 'B1 | NOISE | - | - | - | "runs alpha batches" | a wording change', '2.1.901 | none')
    assert result.lines[2:5] == [
        'then, in this order (R8.8):', f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902",
        triaged(out)]
    assert json.loads((out / packets.SETTLED).read_text())['triaged_to'] == '2.1.901'
    assert result.lines[-1] == f'next range, once these commands are run: {CLI} packets --triage --through 2.1.902'


def test_a_missing_pages_held_sections_are_saved_and_hold_their_groups_blocks(world, tmp_path):
    '''A held section's group's blocks are not rebaselined, and
    settled.json carries the hold into verify.'''
    (state.latest_docs(world[1]) / 'events.md').unlink()
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches'),
                   'env-vars.md': DOCS['env-vars.md'].replace('Turns on beta', 'Turns on every beta')})
    out = triage(world, tmp_path)
    i = json.loads((out / packets.INDEX).read_text())
    assert [(b['item'], b['group']) for b in i['blocks']] == [('B1', 'alpha'), ('B2', 'beta')]
    result = settled(out, 'B1 | NOISE | - | - | - | "runs alpha batches" | a wording change',
                     'B2 | NOISE | - | - | - | "Turns on every beta" | a wording change', '2.1.901 | none',
                     '2.1.902 | none')
    assert [line for line in result.lines if 'baseline' in line][:2] == [
        f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902", triaged(out)]
    assert 'held by a missing page: beta.overview beta.reference' in result.lines
    assert json.loads((out / packets.SETTLED).read_text())['held'] == ['beta.overview', 'beta.reference']


def test_the_haiku_case_a_section_the_hints_miss_is_still_pending(world, tmp_path):
    '''R11.5's acceptance case, modelled on 2.1.293 (Haiku 5.5 became the
    `haiku` alias on the Anthropic API): the release's bullet hints only one
    section, while the docs block that changed names more. A verifier that
    answers the bullet and leaves the block out still makes every candidate
    section pending.'''
    latest(world, {'events.md': DOCS['events.md'] + RETRY})
    out = triage(world, tmp_path)
    i = json.loads((out / packets.INDEX).read_text())
    assert [(b['ref'], b['candidates']) for b in i['blocks']] == [
        ('events › Events › Retry', ['beta.overview', 'beta.reference'])]
    assert i['releases'][1]['bullets'][0]['hints'] == ['beta.overview']
    bullet = '2.1.902#1 | TOUCHES | beta.overview | 31 | "| `BETA_ENV` | on |" | "how `BETA_ENV` is read" | reads'
    left_out = settled(out, bullet, '2.1.901 | none', '2.1.902 | beta.overview')
    assert json.loads((out / packets.SETTLED).read_text())['pending'] == ['beta.overview', 'beta.reference']
    assert 'UNSURE or TOUCHES beta.reference: B1: no row' in left_out.lines
    cleared = settled(out, bullet, 'B1 | NOISE | - | - | - | "A retry resends `BETA_ENV`" | retries are not claimed',
                      '2.1.901 | none', '2.1.902 | beta.overview')
    assert json.loads((out / packets.SETTLED).read_text())['pending'] == ['beta.overview']
    assert cleared.clean


def test_a_touches_row_makes_its_section_pending_and_moves_no_checked(world, tmp_path):
    out = triage(world, tmp_path)
    touches = ('2.1.902#2 | TOUCHES | alpha.overview | 14 | "Alpha uses" | "Fixed a crash" | '
               'the crash fix changes the alpha default')
    result = settled(out, touches, '2.1.901 | none', '2.1.902 | alpha.overview')
    assert triaged(out) in result.lines
    assert not any(line.startswith('verify') or ' advance ' in line for line in result.lines)
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['triaged_to'], saved['pending'], saved['reference_only']) == ('2.1.902', ['alpha.overview'], [])
    before = state.parse_baseline((world[0] / state.BASELINE).read_text())
    after = baseline.triaged(before, saved, {'2.1.900', '2.1.901', '2.1.902'}, '2.1.902')
    assert (after['triaged']['release'], after['pending'], after['sections']) == (
        '2.1.902', ['alpha.overview'], before['sections'])


# Every section but beta.overview is tracked: hooks/gate.sh cites alpha.overview.
NO_BETA_OVERVIEW = "[[check]]\nsections = ['alpha.reference', 'beta.reference', 'alpha.extra']\n"


def test_a_reference_only_section_a_row_names_is_listed_not_pending(world, tmp_path):
    write_tree(world[0], {state.CONFORMANCE: NO_BETA_OVERVIEW})
    out = triage(world, tmp_path)
    assert json.loads((out / packets.INDEX).read_text())['reference_only'] == ['beta.overview']
    bullet = '2.1.902#1 | TOUCHES | beta.overview | 31 | "| `BETA_ENV` | on |" | "how `BETA_ENV` is read" | reads'
    result = settled(out, bullet, '2.1.901 | none', '2.1.902 | beta.overview')
    assert result.lines[2:] == ['reference-only, waits for its audit: beta.overview', 'then, in this order (R8.8):',
                                triaged(out), *TAIL]
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['triaged_to'], saved['pending'], saved['reference_only']) == ('2.1.902', [], ['beta.overview'])


def test_an_unsure_reference_only_section_is_listed_not_pending(world, tmp_path):
    '''No coverage line for 2.1.902: its bullet hints at beta.overview, so
    beta.overview is UNSURE, and as a reference-only section it waits.'''
    write_tree(world[0], {state.CONFORMANCE: NO_BETA_OVERVIEW})
    out = triage(world, tmp_path)
    result = settled(out, '2.1.901 | none')
    assert 'reference-only, waits for its audit: beta.overview' in result.lines
    assert not any(line.startswith(('UNSURE', 'pending')) for line in result.lines)
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['pending'], saved['reference_only'], saved['rows']) == ([], ['beta.overview'], {})


def test_a_triage_that_moves_no_cursor_still_records_its_pending_sections(world, tmp_path):
    '''An owner item on the range's oldest release leaves no release to
    move the cursor to, and the pending sections are still recorded.'''
    s = state.parse_baseline((world[0] / state.BASELINE).read_text())
    s['triaged'] = {'release': '2.1.901', 'date': '2026-10-01'}
    (world[0] / state.BASELINE).write_text(state.dump_baseline(s))
    out = triage(world, tmp_path)
    bullet = '2.1.902#1 | TOUCHES | beta.overview | 31 | "| `BETA_ENV` | on |" | "how `BETA_ENV` is read" | reads'
    result = settled(out, bullet, '2.1.902#2 | broken', '2.1.902 | beta.overview')
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['triaged_to'], saved['pending']) == (None, ['beta.overview'])
    assert triaged(out) in result.lines


def test_a_noise_bullet_whose_quote_fails_falls_back_to_its_hints_or_caps_the_cursor(world, tmp_path):
    '''Review finding 3: a NOISE row's failed quote never clears its item.
    A bullet's falls back to its hints, as a broken bullet row does, or is
    an owner item that caps the cursor below its release.'''
    out = triage(world, tmp_path)
    hinted = '2.1.901#1 | NOISE | - | - | - | "not in the bullet" | harmless'
    bare = '2.1.902#2 | NOISE | - | - | - | "not in the bullet" | harmless'
    result = settled(out, hinted, bare, '2.1.901 | none', '2.1.902 | none')
    assert "UNSURE or TOUCHES alpha.reference: 2.1.901#1: its NOISE row's source quote was not found" in result.lines
    assert ("owner: 2.1.902#2: its NOISE row's source quote was not found, and its bullet hits no section's terms"
            in result.lines)
    assert json.loads((out / packets.SETTLED).read_text())['triaged_to'] == '2.1.901'
    assert triaged(out) in result.lines


def test_a_bullets_owner_item_caps_the_cursor_below_its_release(world, tmp_path):
    '''Review finding 4: the cap reads an owner item's release, not its
    wording.'''
    out = triage(world, tmp_path)
    result = settled(out, '2.1.902#2 | broken', '2.1.901 | none', '2.1.902 | none')
    assert "owner: 2.1.902#2: its row does not parse, and its bullet hits no section's terms" in result.lines
    assert triaged(out) in result.lines
    assert json.loads((out / packets.SETTLED).read_text())['triaged_to'] == '2.1.901'


def test_an_owner_item_stops_the_cursor_below_its_release(world, tmp_path):
    out = triage(world, tmp_path)
    settled(out, '2.1.902#2 | broken', '2.1.901 | none', '2.1.902 | none')
    assert json.loads((out / packets.SETTLED).read_text())['triaged_to'] == '2.1.901'


def test_owner_items_at_two_releases_stop_the_cursor_below_the_oldest(world, tmp_path):
    '''2.1.903 has no coverage line and hits no terms, an owner item at
    2.1.903; the broken 2.1.902#2 row is one at 2.1.902. The older one caps.'''
    latest(world, {'changelog.md': DOCS['changelog.md'].replace(
        '<Update label="2.1.902"', '<Update label="2.1.903" description="October 3, 2026">\n'
        '  * Fixed a typo\n</Update>\n\n<Update label="2.1.902"')})
    out = triage(world, tmp_path)
    result = settled(out, '2.1.902#2 | broken', '2.1.901 | none', '2.1.902 | none')
    assert [line for line in result.lines if line.startswith('owner:')] == [
        "owner: 2.1.902#2: its row does not parse, and its bullet hits no section's terms",
        "owner: 2.1.903: no coverage line, and its bullets hit no section's terms"]
    assert json.loads((out / packets.SETTLED).read_text())['triaged_to'] == '2.1.901'


def test_a_source_quote_counts_only_within_its_own_item(world, tmp_path):
    '''The packet's own scaffolding and another item's text are no source
    for an item: a NOISE row quoting them becomes UNSURE.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    scaffold = 'B1 | NOISE | - | - | - | "Current text:" | the packet\'s own words'
    other = '2.1.902#1 | NOISE | - | - | - | "Fixed a crash" | another bullet\'s words'
    result = settled(out, scaffold, other, '2.1.901 | none', '2.1.902 | none')
    assert result.lines[2:4] == [f'  quote not found, NOISE becomes UNSURE: {scaffold}',
                                 f'  quote not found, NOISE becomes UNSURE: {other}']
    assert "UNSURE or TOUCHES alpha.overview: B1: its NOISE row's source quote was not found" in result.lines
    assert "UNSURE or TOUCHES beta.overview: 2.1.902#1: its NOISE row's source quote was not found" in result.lines


def test_a_noise_rows_guide_quote_is_checked_when_given(world, tmp_path):
    '''Second review, finding 3: a NOISE row may leave its guide quote out,
    but one it gives must be found, or the row becomes UNSURE.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    noise = 'B1 | NOISE | alpha.overview | 14 | "guide fiction" | "runs alpha batches" | harmless'
    result = settled(out, noise, '2.1.901 | none', '2.1.902 | none')
    assert f'  quote not found, NOISE becomes UNSURE: {noise}' in result.lines
    assert "UNSURE or TOUCHES alpha.overview: B1: its NOISE row's guide quote was not found" in result.lines
    assert not any('rebaseline' in line for line in result.lines)
    assert not result.clean


def test_a_noise_row_whose_why_is_a_dash_does_not_parse(world, tmp_path):
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    dash = 'B1 | NOISE | - | - | - | "runs alpha batches" | -'
    result = settled(out, dash, '2.1.901 | none', '2.1.902 | none')
    assert f'  unparseable row: {dash}' in result.lines
    assert 'UNSURE or TOUCHES alpha.overview: B1: no row' in result.lines


def test_a_block_rows_failed_quote_makes_every_candidate_pending(world, tmp_path):
    '''C1 (final review): a TOUCHES or UNSURE block row whose quote fails
    never clears the block's other candidates, so a verify of the row's own
    section alone never rebaselines the block.'''
    latest(world, {'events.md': DOCS['events.md'] + RETRY})
    out = triage(world, tmp_path)
    slip = ('B1 | TOUCHES | beta.overview | 31 | "| `BETA_ENV` | on |" | "A retry resends BETA_ENV" | '
            'retries now resend it')
    result = settled(out, slip, '2.1.901 | none', '2.1.902 | beta.overview')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 1 item(s) answered, 2 of 2 release(s) covered; 1 quote(s) not found; 0 unparseable line(s); '
        '0 left out',
        f'  quote not found, TOUCHES becomes UNSURE: {slip}',
        'UNSURE or TOUCHES beta.overview: B1: TOUCHES, quote not found; 2.1.902: its coverage line names it',
        'UNSURE or TOUCHES beta.reference: B1: TOUCHES, quote not found',
        'pending for the move: beta.overview beta.reference',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['pending'], saved['cleared']) == (['beta.overview', 'beta.reference'],
                                                   ['alpha.overview', 'alpha.reference'])
    v = packets.verify(load(world), tmp_path / 'v', [], out / packets.SETTLED)[0]
    follow = settled(v, 'L31 | BETA_ENV on | CONFIRMED | env-vars.md:14 | "Turns on beta" | -')
    assert [line for line in follow.lines if 'baseline' in line] == [
        f'  {CLI} baseline advance beta.overview --to 2.1.902', f'  {CLI} baseline stamp']


def test_a_broken_row_flags_what_it_names_beside_a_valid_row_for_its_block(world, tmp_path):
    '''I1 (a): a line that does not parse still flags each section it names,
    and each candidate of a block it names that another row answered, so
    that block is not rebaselined.'''
    latest(world, {'events.md': DOCS['events.md'] + RETRY})
    out = triage(world, tmp_path)
    broken = ('B1 | TOUCHES | beta.reference | 40 | "`BetaEvent` fires." | "with each `BetaEvent` | '
              'the payload now retries')
    result = settled(out, 'B1 | NOISE | - | - | - | "A retry resends `BETA_ENV`" | retries are not claimed', broken,
                     '2.1.901 | none', '2.1.902 | none')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 1 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 1 unparseable line(s); '
        '0 left out',
        f'  unparseable row: {broken}',
        'UNSURE or TOUCHES beta.overview: B1: its row does not parse',
        'UNSURE or TOUCHES beta.reference: B1: its row does not parse',
        'pending for the move: beta.overview beta.reference',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    assert not result.clean


@pytest.mark.parametrize('earlier, later', [((), ()), ((), ('2.1.901 | none',)), (('2.1.901 | none',), ())],
                         ids=['alone', 'then-none', 'none-first'])
def test_a_broken_coverage_line_flags_its_sections_and_leaves_its_release_uncovered(world, tmp_path, earlier, later):
    '''I1 (a) and (b): a coverage line that does not parse flags each
    section it names, and its release stays uncovered whatever another line
    says about it, before or after it (fix round 1, C).'''
    out = triage(world, tmp_path)
    broken = '2.1.901 | alpha.overview; beta.overview'
    result = settled(out, *earlier, broken, *later, '2.1.902 | none')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 0 item(s) answered, 1 of 2 release(s) covered; 0 quote(s) not found; 1 unparseable line(s); '
        '1 left out',
        f'  unparseable coverage line: {broken}',
        'UNSURE or TOUCHES alpha.overview: 2.1.901: its coverage line does not parse',
        'UNSURE or TOUCHES alpha.reference: 2.1.901: its coverage line does not parse',
        'UNSURE or TOUCHES beta.overview: 2.1.901: its coverage line does not parse',
        'pending for the move: alpha.overview alpha.reference beta.overview',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    assert not result.clean


@pytest.mark.parametrize('broken, named, sent', [
    ('**2.1.901** | alpha.overview', ['alpha.overview'], 'alpha.overview alpha.reference'),
    ('2.1.901: | alpha.overview', ['alpha.overview'], 'alpha.overview alpha.reference'),
    ('the 2.1.901 bullets | all noise', [], 'alpha.reference'),
], ids=['bold', 'colon', 'prose'])
def test_a_broken_line_that_opens_with_a_release_leaves_it_uncovered(world, tmp_path, broken, named, sent):
    '''Fix round 1, B: a broken line whose first field names a release is a
    coverage line however it marks the label up, so `2.1.901 | none` beside
    it still leaves 2.1.901 uncovered, as at f67869d.'''
    out = triage(world, tmp_path)
    result = settled(out, broken, '2.1.901 | none', '2.1.902 | none')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 0 item(s) answered, 1 of 2 release(s) covered; 0 quote(s) not found; 1 unparseable line(s); '
        '1 left out',
        f'  unparseable row: {broken}',
        *(f'UNSURE or TOUCHES {sid}: a row that does not parse names it' for sid in named),
        'UNSURE or TOUCHES alpha.reference: 2.1.901: its coverage line does not parse',
        f'pending for the move: {sent}',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]


def test_a_release_a_broken_row_only_mentions_stays_covered(world, tmp_path):
    '''Fix round 1, B: only a coverage line that does not parse leaves its
    release uncovered. A broken row whose text mentions 2.1.901 after its
    first field still flags the section and block it names, and
    `2.1.901 | none` covers 2.1.901. A broken row that only mentions a
    release can do nothing with it, so it holds the whole packet.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    broken = 'B1 | TOUCHES | alpha.overview | 14 | "Alpha uses" | "runs alpha batches | it moved in 2.1.901'
    result = settled(out, broken, '2.1.901 | none', '2.1.902 | none')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 0 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 1 unparseable line(s); '
        '1 left out',
        f'  unparseable row: {broken}',
        'UNSURE or TOUCHES alpha.overview: B1: its row does not parse; B1: no row',
        'pending for the move: alpha.overview',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    only = 'the remaining bullets | all noise, 2.1.901 included'
    alone = settled(out, 'B1 | NOISE | - | - | - | "runs alpha batches" | a wording change', only, '2.1.901 | none',
                    '2.1.902 | none')
    why = 'a row that does not parse names no section, block or bullet'
    assert [line for line in alone.lines if line.startswith(('report', 'UNSURE', 'nothing', '  '))] == [
        'report: 1 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 1 unparseable line(s); '
        '0 left out', f'  unparseable row: {only}',
        *(f'UNSURE or TOUCHES {sid}: {why}' for sid in ('alpha.overview', 'alpha.reference', 'beta.overview',
                                                         'beta.reference')),
        triaged(out), *TAIL]


def test_a_report_written_as_a_list_parses_as_rows(world, tmp_path):
    '''I1 (d): a leading list marker is no part of a row.'''
    out = triage(world, tmp_path)
    touches = ('2.1.902#2 | TOUCHES | alpha.overview | 14 | "Alpha uses" | "Fixed a crash" | '
               'the crash fix changes the alpha default')
    result = settled(out, f'- {touches}', '* 2.1.901 | none', '1) 2.1.902 | alpha.overview')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 1 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 0 unparseable line(s); '
        '0 left out',
        'UNSURE or TOUCHES alpha.overview: 2.1.902#2: TOUCHES; 2.1.902: its coverage line names it',
        'pending for the move: alpha.overview',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    assert result.clean
    assert report_grammar.report_lines('+ alpha.overview | none\n2. B | 2.1.901 | x | changelog.md:14') == [
        'alpha.overview | none', 'B | 2.1.901 | x | changelog.md:14']


def test_a_broken_line_that_names_nothing_makes_every_section_in_the_packet_pending(world, tmp_path):
    '''I1 (c): a line that does not parse and names no section, block or
    bullet holds the whole packet, as verify's unattributable line does:
    every section is pending, and no block is rebaselined.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    stray = 'the remaining items | all noise'
    result = settled(out, 'B1 | NOISE | - | - | - | "runs alpha batches" | a wording change', stray,
                     '2.1.901 | none', '2.1.902 | none')
    why = 'a row that does not parse names no section, block or bullet'
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 1 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 1 unparseable line(s); '
        '0 left out',
        f'  unparseable row: {stray}',
        *(f'UNSURE or TOUCHES {sid}: {why}' for sid in ('alpha.overview', 'alpha.reference', 'beta.overview',
                                                         'beta.reference')),
        'pending for the move: alpha.overview alpha.reference beta.overview beta.reference',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    assert not result.clean


def test_a_block_row_that_flags_another_groups_section_holds_the_blocks_rebaseline(world, tmp_path):
    '''I2 (owner's design a): beta's verify packet carries none of alpha's
    blocks, so an alpha block whose row sends beta.overview to verify is not
    rebaselined while beta.overview stays flagged.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    cross = ('B1 | TOUCHES | beta.overview | 31 | "| `BETA_ENV` | on |" | "runs alpha batches" | '
             'the tool now reads BETA_ENV')
    result = settled(out, cross, '2.1.901 | none', '2.1.902 | none')
    assert result.lines == [
        f'cc-guide settle: triage, {out}',
        'report: 1 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found; 0 unparseable line(s); '
        '0 left out',
        'UNSURE or TOUCHES beta.overview: B1: TOUCHES',
        'pending for the move: beta.overview',
        'then, in this order (R8.8):',
        triaged(out),
        *TAIL]
    assert result.clean


# ---- verify and audit --------------------------------------------------------

def review(world, tmp_path, sids=('alpha.overview', 'alpha.reference'), settled_triage=None):
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    return packets.verify(load(world), tmp_path / 'v', list(sids), settled_triage)[0]


GOOD = 'L14 | Alpha uses ALPHA_TOOL | STALE | tools.md:5 | "runs alpha batches" | Alpha batches with `ALPHA_TOOL`.'


def test_a_verify_report_lists_corrections_owners_calls_and_the_bookkeeping(world, tmp_path):
    write_tree(tmp_path / 't', {packets.SETTLED: json.dumps(
        {'mode': 'triage', 'triaged_to': '2.1.902', 'pending': ['alpha.overview'], 'cleared': [], 'rows': {}})})
    out = review(world, tmp_path, settled_triage=tmp_path / 't' / packets.SETTLED)
    result = settled(out, report_grammar.VERIFY_ROW, GOOD,
                     'L19 | Set ALPHA_ENV | CONFIRMED | changelog.md:14 | "Added `ALPHA_ENV`" | -',
                     'L19 | the tick span | NOT FOUND | - | - | -',
                     'L14 | prefer alpha | JUDGMENT | - | - | -',
                     'B | 2.1.901 | adds ALPHA_ENV to the alpha tools | changelog.md:14',
                     'C | the guide never says what ALPHA_TOOL costs')
    assert result.lines == [
        f'cc-guide settle: verify alpha, {out}',
        "report: 1 confirmed, 1 correction(s), 3 owner's call, 0 unverified",
        'corrections, to apply to the guide in the working tree:',
        '  L14 alpha.overview STALE: Alpha uses ALPHA_TOOL → Alpha batches with `ALPHA_TOOL`. '
        '(tools.md:5: "runs alpha batches")',
        "owner's call, never applied:",
        '  L19 alpha.reference NOT FOUND: the tick span',
        '  L14 alpha.overview JUDGMENT: prefer alpha',
        '  omission: the guide never says what ALPHA_TOOL costs',
        'unverified, discarded:',
        'changelog items (B):',
        '  2.1.901 | adds ALPHA_ENV to the alpha tools | changelog.md:14',
        'then, in this order (R8.8), once every correction is applied; for one you leave for the owner, settle '
        'again with --hold <section>, which holds the section and keeps its accept:',
        f'  {CLI} baseline accept alpha.overview --substantive   # only the sections you changed',
        f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902",
        f'  {CLI} baseline advance alpha.overview alpha.reference --to 2.1.902',
        *TAIL,
        "a correction that resolves a conformance gap removes its [[exception]] from build/cc_guide/conformance.toml "
        "in the same change; lint's STALE lines then name the citing files of each section whose `changed` moved"]
    assert result.clean


def test_a_failed_verify_quote_is_discarded_and_holds_its_section(world, tmp_path):
    '''R8.8 step 1: the refresh's rule, the opposite of triage's escalation.
    A discarded correction holds its section, so nothing advances past it.'''
    out = review(world, tmp_path)
    bad = 'L14 | Alpha uses ALPHA_TOOL | WRONG | tools.md:5 | "runs alpha slowly" | Alpha batches.'
    result = settled(out, bad, 'L19 | Set ALPHA_ENV | CONFIRMED | tools.md:1 | "not on the page" | -')
    assert result.lines[1:8] == [
        "report: 0 confirmed, 0 correction(s), 0 owner's call, 2 unverified",
        'corrections, to apply to the guide in the working tree:',
        "owner's call, never applied:",
        'unverified, discarded:',
        f'  quote not found, discarded: {bad}',
        '  quote not found, discarded: L19 | Set ALPHA_ENV | CONFIRMED | tools.md:1 | "not on the page" | -',
        'changelog items (B):']
    assert result.lines[8:10] == ['left out (no surviving row, no none line), so held: alpha.overview alpha.reference',
                                  'held, neither advanced nor audited: alpha.overview alpha.reference']
    assert not any('rebaseline' in line or 'accept' in line for line in result.lines if line.startswith('  '))
    assert not result.clean


def test_a_correction_next_to_a_todo_owner_or_outside_the_packet_is_the_owners_call(world, tmp_path):
    out = review(world, tmp_path, sids=('alpha.reference',))
    guide = (out / packets.GUIDE).read_text().split('\n')
    guide[17] = '<!-- TODO(owner): decide the alpha stance -->'  # line 18, just above line 19
    (out / packets.GUIDE).write_text('\n'.join(guide))
    near = 'L19 | Set ALPHA_ENV | STALE | tools.md:5 | "runs alpha batches" | Set ALPHA_ENV twice.'
    result = settled(out, near, GOOD)
    assert result.lines[3:6] == [
        "owner's call, never applied:",
        '  L19 alpha.reference STALE (next to a TODO(owner), report-only): Set ALPHA_ENV → Set ALPHA_ENV twice.',
        "  L14 alpha.overview STALE (outside this packet's sections, so it holds nothing; "
        '/cc-guide verify alpha.overview reviews it): Alpha uses ALPHA_TOOL → Alpha batches with `ALPHA_TOOL`.']


def test_a_todo_owner_reaches_through_the_first_list_item_after_it(world, tmp_path):
    '''The guide's TODO names "the first bullet below": the bullet after it
    is checkable again (the 2026-10-12 application run's L426).'''
    out = review(world, tmp_path, sids=('alpha.reference',))
    guide = (out / packets.GUIDE).read_text().split('\n')
    guide[17:20] = ['<!-- TODO(owner): decide the alpha stance -->', '- Set `ALPHA_ENV`.', '- Run alpha batches.']
    (out / packets.GUIDE).write_text('\n'.join(guide))
    first = 'L19 | Set ALPHA_ENV | STALE | tools.md:5 | "runs alpha batches" | Set ALPHA_ENV twice.'
    second = 'L20 | Run alpha batches | STALE | tools.md:5 | "runs alpha batches" | Run them twice.'
    result = settled(out, first, second)
    assert result.lines[2:6] == [
        'corrections, to apply to the guide in the working tree:',
        '  L20 alpha.reference STALE: Run alpha batches → Run them twice. (tools.md:5: "runs alpha batches")',
        "owner's call, never applied:",
        '  L19 alpha.reference STALE (next to a TODO(owner), report-only): Set ALPHA_ENV → Set ALPHA_ENV twice.']


def test_a_line_range_inside_one_section_is_a_row_for_that_section(world, tmp_path):
    '''Owner ruling, 2026-12-10: verifiers wrote `L44-52 | ...`, which fell in
    no section and so held every section in the packet. A range whose two
    ends fall in one section is a row for that section, checked as any row.'''
    out = review(world, tmp_path, settled_triage=triage_file(tmp_path))
    ranged = 'L19-20 | Set ALPHA_ENV | CONFIRMED | tools.md:5 | "runs alpha batches" | -'
    stale = 'L14-15 | Alpha uses ALPHA_TOOL | STALE | tools.md:5 | "runs alpha batches" | Alpha batches.'
    result = settled(out, stale, ranged)
    assert result.lines[1:4] == [
        "report: 1 confirmed, 1 correction(s), 0 owner's call, 0 unverified",
        'corrections, to apply to the guide in the working tree:',
        '  L14-15 alpha.overview STALE: Alpha uses ALPHA_TOOL → Alpha batches. (tools.md:5: "runs alpha batches")']
    assert f'  {CLI} baseline advance alpha.overview alpha.reference --to 2.1.902' in result.lines
    assert result.clean


@pytest.mark.parametrize('line', ['L14-15 | x | WRONG | tools.md:5 | "fabricated" | Else.',
                                  'L14-15 | x | STALE | tools.md:5 | "runs alpha batches" | -'],
                         ids=['discarded', 'no-wording'])
def test_a_line_range_row_is_checked_and_held_as_any_row(world, tmp_path, line):
    out = review(world, tmp_path)
    result = settled(out, line, 'alpha.reference | none')
    assert 'held, neither advanced nor audited: alpha.overview' in result.lines


def test_a_line_range_reaching_a_todo_owner_is_the_owners_call(world, tmp_path):
    out = review(world, tmp_path, sids=('alpha.reference',))
    todo_guide(out, ['<!-- TODO(owner): settle the span -->', '- Set `ALPHA_ENV`.', ''])
    ranged = 'L17-19 | Set ALPHA_ENV | STALE | tools.md:5 | "runs alpha batches" | Set it twice.'
    result = settled(out, ranged)
    assert ('  L17-19 alpha.reference STALE (next to a TODO(owner), report-only): Set ALPHA_ENV → Set it twice.'
            in result.lines)
    assert 'held, neither advanced nor audited: alpha.reference' in result.lines


@pytest.mark.parametrize('line', ['L99x | a claim | STALE | tools.md:5 | "runs" | x',
                                  # Owner ruling, 2026-12-10: a range across two sections, or a reversed one, names
                                  # no one section, so it still holds them all.
                                  'L14-19 | a claim | CONFIRMED | tools.md:5 | "runs alpha batches" | -',
                                  'L15-14 | a claim | CONFIRMED | tools.md:5 | "runs alpha batches" | -',
                                  # Review finding 11: past the guide's end is in no section.
                                  'L999 | an invented claim | WRONG | tools.md:5 | "runs alpha batches" | Else.',
                                  # m1 (final review): the fixture guide has 40 lines, so line 41 is past its end.
                                  'L41 | an invented claim | WRONG | tools.md:5 | "runs alpha batches" | Else.'])
def test_an_unattributable_line_holds_every_section(world, tmp_path, line):
    out = review(world, tmp_path)
    result = settled(out, line, GOOD, 'alpha.reference | none')
    assert 'held, neither advanced nor audited: alpha.overview alpha.reference' in result.lines
    assert f'  unparseable: {line}' in result.lines


def test_a_doc_quote_counts_only_in_the_docs_or_the_packets_changelog(world, tmp_path):
    '''Review finding 1: the verifier's own report, the guide copy and the
    index are no docs. Only the head snapshot's pages and the packet's
    changelog.md are.'''
    out = review(world, tmp_path, sids=('alpha.overview',))
    rows = ['L14 | Alpha uses ALPHA_TOOL | STALE | report.md:1 | "Alpha uses ALPHA_TOOL" | Alpha batches.',
            'L14 | Alpha uses ALPHA_TOOL | WRONG | guide.md:14 | "Alpha uses `ALPHA_TOOL`" | Alpha batches.',
            'L14 | Alpha uses ALPHA_TOOL | PARTIAL | index.json:1 | "mode" | Alpha batches.']
    result = settled(out, *rows, 'L14 | ALPHA_ENV arrived | CONFIRMED | changelog.md:14 | "Added `ALPHA_ENV`" | -')
    assert [line for line in result.lines if line.startswith('  quote not found')] == [
        f'  quote not found, discarded: {r}' for r in rows]
    assert result.lines[1] == "report: 1 confirmed, 0 correction(s), 0 owner's call, 3 unverified"


def test_a_section_needs_a_surviving_row_or_a_none_line(world, tmp_path):
    '''Review finding 2: a section the report says nothing verifiable about
    was not reviewed, so it is held. `<section> | none` says it holds no
    checkable claim.'''
    out = review(world, tmp_path)
    left = settled(out, GOOD)
    assert 'left out (no surviving row, no none line), so held: alpha.reference' in left.lines
    assert not left.clean
    answered = settled(out, GOOD, 'alpha.reference | none')
    assert not any(line.startswith(('left out', 'held')) for line in answered.lines)
    assert answered.clean


@pytest.mark.parametrize('text', ['', 'No report could be produced.\n'])
def test_an_empty_or_prose_only_report_holds_every_section(world, tmp_path, text):
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = packets.audit(load(world), tmp_path / 'a', 'alpha')
    (out / packets.REPORT).write_text(text)
    result = settle.settle(out)
    assert 'left out (no surviving row, no none line), so held: alpha.overview alpha.reference' in result.lines
    assert not any(('audited' in line or 'rebaseline' in line) for line in result.lines if line.startswith('  '))
    assert not result.clean


def test_a_dash_is_no_proposed_wording(world, tmp_path):
    '''Review finding 9: `-` marks an empty field, so it proposes nothing.'''
    out = review(world, tmp_path, sids=('alpha.overview',))
    dash = 'L14 | Alpha uses ALPHA_TOOL | STALE | tools.md:5 | "runs alpha batches" | -'
    result = settled(out, dash)
    assert f'  no proposed wording, discarded: {dash}' in result.lines
    assert 'held, neither advanced nor audited: alpha.overview' in result.lines


def test_a_claim_may_hold_pipes_when_a_verdict_follows_them(world, tmp_path):
    '''Guide line 145's row in the 2026-10-20 round-2 verify held `||` in its
    claim, did not parse and held its section. The claim runs to the first
    `|` that a verdict and a doc reference follow; the proposed wording, the
    last field, keeps its own pipes.'''
    out = review(world, tmp_path)
    confirmed = 'L19 | append || true, or pipe it | to cat | CONFIRMED | changelog.md:14 | "Added `ALPHA_ENV`" | -'
    stale = 'L14 | Alpha uses a || b | STALE | tools.md:5 | "runs alpha batches" | Alpha batches `a | b`.'
    result = settled(out, confirmed, stale)
    assert result.lines[1:5] == [
        "report: 1 confirmed, 1 correction(s), 0 owner's call, 0 unverified",
        'corrections, to apply to the guide in the working tree:',
        '  L14 alpha.overview STALE: Alpha uses a || b → Alpha batches `a | b`. (tools.md:5: "runs alpha batches")',
        "owner's call, never applied:"]
    assert not any(line.startswith(('held', 'left out')) for line in result.lines)
    assert result.clean


@pytest.mark.parametrize('line', ['L19 | a || b | MAYBE | tools.md:5 | "runs alpha batches" | -',
                                  'L19 | a || b | CONFIRMED | tools | "runs alpha batches" | -'],
                         ids=['no-verdict', 'no-doc-reference'])
def test_a_claim_with_pipes_and_no_verdict_and_doc_reference_after_them_holds_its_section(world, tmp_path, line):
    out = review(world, tmp_path)
    result = settled(out, GOOD, line)
    assert f'  unparseable: {line}' in result.lines
    assert 'held, neither advanced nor audited: alpha.reference' in result.lines


def test_a_broken_b_or_c_row_is_unparseable_and_holds_nothing(world, tmp_path):
    '''Review finding 12.'''
    out = review(world, tmp_path)
    rows = ['B | 2.1.297', 'B | 2.1.901 | adds ALPHA_ENV | changelog', 'C | -',
            # Second review, finding 9: only a release label and a changelog.md line.
            'B | 2.1.901 | adds ALPHA_ENV | report.md:1', 'B | banana | adds ALPHA_ENV | changelog.md:14',
            'B | 2.1.901 | adds ALPHA_ENV | changelog.md:0']
    result = settled(out, GOOD, 'alpha.reference | none', *rows)
    assert [line for line in result.lines if line.startswith('  unparseable')] == [
        f'  unparseable: {r}' for r in rows]
    assert not any(line.startswith('held') for line in result.lines)
    assert not result.clean


@pytest.mark.parametrize('extra', [
    ('beta.overview | none',),  # m3: a well-formed none line for a section outside the packet
    ('C | omission', 'B | version | one line | changelog.md:line'),  # m2: the B and C templates, echoed
    ('| Line | Claim | Verdict | Doc | Quote | Wording |', '|---|---|---|---|---|---|'),  # m9: a table's header
], ids=['none-outside', 'templates', 'table-header'])
def test_a_line_that_says_nothing_about_the_packet_holds_nothing(world, tmp_path, extra):
    '''m2, m3 and m9 (final review): such a line is no unparseable row, so
    the report settles as it would without it.'''
    out = review(world, tmp_path)
    alone = settled(out, GOOD, 'alpha.reference | none')
    assert alone.clean
    assert settled(out, GOOD, 'alpha.reference | none', *extra) == alone


CONFIRMS = 'L19 | Set ALPHA_ENV | CONFIRMED | tools.md:5 | "runs alpha batches" | -'


@pytest.mark.parametrize('extra, holds', [
    ('L19 | x | BOGUS | tools.md:5 | "runs alpha batches" | Else.', True),  # an attributable A row that does not parse
    ('L19 | x | WRONG | tools.md:5 | "fabricated" | Else.', True),  # a discarded correction
    ('L19 | stance | JUDGMENT (mechanism STALE) | tools.md:5 | "fabricated" | -', True),  # a discarded mechanism row
    ('L19 | x | CONFIRMED | tools.md:5 | "fabricated" | -', False),  # a discarded confirmation holds nothing
    ('L19 | x | STALE | tools.md:5 | "runs alpha batches" | -', True),  # a correction with no wording
    ('L19 | stance | JUDGMENT (mechanism STALE) | tools.md:5 | "runs alpha batches" | -', True),  # a mechanism row
    ('alpha.reference | some', True),  # a none line in the packet that does not say none
    # Owner ruling, 2026-12-10: a none line with words after `none` never answers, but holds nothing by itself.
    ('alpha.reference | none beyond the rows above', False),
], ids=['unparseable', 'discarded-correction', 'discarded-mechanism', 'discarded-confirmation', 'no-wording',
        'mechanism', 'broken-none', 'none-with-words'])
def test_each_hold_rule_alone_holds_its_section(world, tmp_path, extra, holds):
    '''I3 (final review): a CONFIRMED row answers alpha.reference, so the
    rule under test is the only thing that holds it.'''
    out = review(world, tmp_path, settled_triage=triage_file(tmp_path))
    result = settled(out, GOOD, CONFIRMS, extra)
    advance = ['alpha.overview'] + ([] if holds else ['alpha.reference'])
    assert [line for line in result.lines if line.startswith(('held', f'  {CLI} baseline advance'))] == [
        *(['held, neither advanced nor audited: alpha.reference'] if holds else []),
        f"  {CLI} baseline advance {' '.join(advance)} --to 2.1.902"]


@pytest.mark.parametrize('line', ['alpha.reference | none beyond the rows above',
                                  'alpha.reference | None (L19 rows carry it)'])
def test_a_none_line_with_more_words_is_listed_and_never_answers(world, tmp_path, line):
    '''Owner ruling, 2026-12-10: settle still never reads prose as none, so
    such a line answers nothing and is listed. A section that only it
    answers is held as left out; one a surviving row answers is not.'''
    out = review(world, tmp_path)
    alone = settled(out, GOOD, line)
    assert f'  unparseable: {line}' in alone.lines
    assert 'left out (no surviving row, no none line), so held: alpha.reference' in alone.lines
    assert not alone.clean
    answered = settled(out, GOOD, CONFIRMS, line)
    assert f'  unparseable: {line}' in answered.lines
    assert not any(row.startswith(('held', 'left out')) for row in answered.lines)


def test_a_discarded_row_outside_the_packet_holds_nothing(world, tmp_path):
    '''I3, S24: a discarded correction to a section outside the packet, one
    its triage cleared, holds nothing, so the block that section resolves is
    rebaselined.'''
    saved = triage_file(tmp_path, pending=['alpha.reference'], cleared=['alpha.overview'])
    out = review(world, tmp_path, sids=('alpha.reference',), settled_triage=saved)
    result = settled(out, 'alpha.reference | none',
                     'L14 | Alpha uses ALPHA_TOOL | WRONG | tools.md:5 | "fabricated" | Else.')
    assert [line for line in result.lines if 'baseline' in line] == [
        f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902",
        f'  {CLI} baseline advance alpha.reference --to 2.1.902', f'  {CLI} baseline stamp']
    assert not any(line.startswith('held') for line in result.lines)


def test_a_block_waits_until_every_candidate_is_resolved(world, tmp_path):
    '''I3: the Retry block's candidates are both beta sections, so holding
    either keeps it from being rebaselined.'''
    latest(world, {'events.md': DOCS['events.md'] + RETRY})
    out = packets.verify(load(world), tmp_path / 'v', ['beta.overview', 'beta.reference'], None)[0]
    (out / packets.REPORT).write_text('beta.overview | none\nbeta.reference | none\n')
    assert [line for line in settle.settle(out).lines if 'rebaseline' in line] == [
        f"  {CLI} baseline rebaseline beta 'events › Events › Retry' --head 2.1.902"]
    assert not any('rebaseline' in line for line in settle.settle(out, ['beta.reference']).lines)


def test_a_quote_a_row_need_not_give_is_still_checked_when_given(world, tmp_path):
    '''Review finding 13: JUDGMENT and NOT FOUND may leave their quote out,
    but a quote they give is re-grepped like any other.'''
    out = review(world, tmp_path)
    rows = ['L14 | prefer alpha | JUDGMENT | tools.md:5 | "does not exist" | -',
            'L19 | the tick span | NOT FOUND | tools.md:5 | "nor does this" | -']
    result = settled(out, GOOD, 'L19 | Set ALPHA_ENV | CONFIRMED | changelog.md:14 | "Added `ALPHA_ENV`" | -', *rows)
    assert [line for line in result.lines if line.startswith('  quote not found')] == [
        f'  quote not found, discarded: {r}' for r in rows]


def triage_file(tmp_path, **saved):
    write_tree(tmp_path / 't', {packets.SETTLED: json.dumps(
        {'mode': 'triage', 'triaged_to': '2.1.902', 'pending': [], 'cleared': [], 'held': [], 'rows': {}} | saved)})
    return tmp_path / 't' / packets.SETTLED


def todo_guide(out, lines):
    guide = (out / packets.GUIDE).read_text().split('\n')
    guide[17:20] = lines
    (out / packets.GUIDE).write_text('\n'.join(guide))


def test_a_correction_left_for_the_owner_holds_its_section(world, tmp_path):
    '''Review finding 7: a correction next to a TODO(owner) is the owner's
    call, so it holds its section: no advance, and no rebaseline of a block
    it is a candidate of. One outside the packet's sections holds nothing
    (second review, finding 1): the packet neither reviews nor advances its
    section, so the block its triage cleared is rebaselined.'''
    saved = triage_file(tmp_path, pending=['alpha.reference'], cleared=['alpha.overview'])
    out = review(world, tmp_path, sids=('alpha.reference',), settled_triage=saved)
    todo_guide(out, ['<!-- TODO(owner): decide the alpha stance -->', '- Set `ALPHA_ENV`.', ''])
    near = 'L19 | Set ALPHA_ENV | STALE | tools.md:5 | "runs alpha batches" | Set ALPHA_ENV twice.'
    result = settled(out, near, GOOD)
    assert 'held, neither advanced nor audited: alpha.reference' in result.lines
    assert [line for line in result.lines if 'baseline' in line] == [
        f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902", f'  {CLI} baseline stamp']


def test_a_correction_outside_the_packet_never_claims_a_hold_its_triage_already_advanced(world, tmp_path):
    '''Second review, finding 1: the triage's commands advanced the sections
    it cleared before this verify ran, so a correction in one of them is the
    owner's call with a verify of its own, never a hold.'''
    out = triage(world, tmp_path)
    settled(out, '2.1.901 | alpha.overview', '2.1.902 | none')
    v = review(world, tmp_path, sids=('alpha.overview',), settled_triage=out / packets.SETTLED)
    wrong = 'L19 | Set ALPHA_ENV | WRONG | tools.md:5 | "runs alpha batches" | Set it twice.'
    result = settled(v, 'L14 | Alpha uses ALPHA_TOOL | CONFIRMED | tools.md:5 | "runs alpha batches" | -', wrong)
    assert ("  L19 alpha.reference WRONG (outside this packet's sections, so it holds nothing; "
            '/cc-guide verify alpha.reference reviews it): Set ALPHA_ENV → Set it twice.') in result.lines
    assert not any(line.startswith('held') for line in result.lines)
    assert f'  {CLI} baseline advance alpha.overview --to 2.1.902' in result.lines
    assert result.clean


def test_a_todo_owner_reach_covers_its_first_items_continuation_lines(world, tmp_path):
    '''Review finding 8: a wrapped first item is in reach to its last line.'''
    out = review(world, tmp_path, sids=('alpha.reference',))
    todo_guide(out, ['<!-- TODO(owner): decide the alpha stance -->', '- Set `ALPHA_ENV`, which',
                     '  wraps onto a second line.', '- Run alpha batches.'])
    wrapped = 'L20 | ALPHA_ENV wraps | STALE | tools.md:5 | "runs alpha batches" | Set it once.'
    second = 'L21 | Run alpha batches | STALE | tools.md:5 | "runs alpha batches" | Run them twice.'
    result = settled(out, wrapped, second)
    assert result.lines[2:6] == [
        'corrections, to apply to the guide in the working tree:',
        '  L21 alpha.reference STALE: Run alpha batches → Run them twice. (tools.md:5: "runs alpha batches")',
        "owner's call, never applied:",
        '  L20 alpha.reference STALE (next to a TODO(owner), report-only): ALPHA_ENV wraps → Set it once.']


def test_a_fenced_example_never_ends_a_todo_reach(world, tmp_path):
    '''Second review, finding 7: a list-like line inside fenced code is no
    list item, so the reach runs on to the first real one.'''
    out = review(world, tmp_path, sids=('alpha.reference',))
    todo_guide(out, ['<!-- TODO(owner): decide the default in the first bullet -->', '```text',
                     '- illustrative syntax', '```', '', '- Alpha default is old.',
                     "  This continuation needs the owner's decision."])
    assert settle.todo_reaches((out / packets.GUIDE).read_text()) == [(18, 24)]
    row = 'L24 | the owner decides | STALE | tools.md:5 | "runs alpha batches" | Decide it.'
    result = settled(out, row)
    assert ('  L24 alpha.reference STALE (next to a TODO(owner), report-only): the owner decides → Decide it.'
            in result.lines)
    assert 'held, neither advanced nor audited: alpha.reference' in result.lines


def test_hold_settles_again_with_a_declined_correction_held_and_keeps_its_accept(world, tmp_path):
    '''A listed correction the session leaves for the owner: `--hold` prints
    the commands again with its section held. accept still lists it, for
    any other correction applied there.'''
    saved = triage_file(tmp_path, pending=['alpha.overview', 'alpha.reference'])
    out = review(world, tmp_path, settled_triage=saved)
    (out / packets.REPORT).write_text(f'{GOOD}\nalpha.reference | none\n')
    result = settle.settle(out, hold=['alpha.overview'])
    assert [line for line in result.lines if 'baseline' in line] == [
        f'  {CLI} baseline accept alpha.overview --substantive   # only the sections you changed',
        f'  {CLI} baseline advance alpha.reference --to 2.1.902', f'  {CLI} baseline stamp']
    assert 'held, neither advanced nor audited: alpha.overview' in result.lines
    assert result.clean
    with pytest.raises(state.SetupError) as err:
        settle.settle(out, hold=['beta.overview'])
    assert str(err.value) == '--hold beta.overview: not a section this packet reviews (alpha.overview, alpha.reference)'


def test_a_verify_packet_holds_what_its_triage_held(world, tmp_path):
    '''Review finding 6: settled.json's holds reach verify's bookkeeping.'''
    saved = triage_file(tmp_path, pending=['alpha.overview', 'alpha.reference'], held=['alpha.overview'])
    out = review(world, tmp_path, settled_triage=saved)
    result = settled(out, GOOD, 'alpha.reference | none')
    assert 'held, neither advanced nor audited: alpha.overview' in result.lines
    assert f'  {CLI} baseline advance alpha.reference --to 2.1.902' in result.lines
    assert not any('rebaseline' in line for line in result.lines)


def test_a_page_with_an_unresolved_changed_block_is_never_rebaselined(world, tmp_path):
    '''Second review, finding 5: baseline rebaselines a page's changed
    blocks together, so while one is held, settle lists none of that page's,
    and every command it does print, baseline runs.'''
    tools = DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches').replace(
        '| `--fast` | Runs fast. |', '| `--fast` | Runs fast with `ALPHA_ENV`. |')
    latest(world, {'tools.md': tools})
    w = load(world)
    out = packets.verify(w, tmp_path / 'v', ['alpha.overview', 'alpha.reference'], triage_file(tmp_path))[0]
    (out / packets.REPORT).write_text('L14 | Alpha uses ALPHA_TOOL | CONFIRMED | tools.md:5 | "runs alpha batches" | -'
                                      '\nalpha.reference | none\n')
    assert not any('rebaseline' in line for line in settle.settle(out, hold=['alpha.overview']).lines)
    whole = [line for line in settle.settle(out).lines if 'rebaseline' in line]
    assert whole == [f"  {CLI} baseline rebaseline alpha 'tools › Tools' 'tools › Tools › Options › `--fast`'"
                     ' --head 2.1.902']
    words = shlex.split(whole[0])
    args = cli.parser().parse_args(words[words.index('build/cc_guide/cli.py') + 1:])
    new, _, _ = baseline.rebaseline(w.state, w.manifest, w.guide, 'alpha', args.refs, state.latest_docs(world[1]),
                                    args.head)  # baseline refuses a page listed in part
    assert new != w.state


def test_verify_never_advances_a_section_past_its_triages_target_backwards(world, tmp_path):
    '''Second review, finding 6: a section checked past the triage's capped
    target is verified but not advanced.'''
    repo = world[0]
    baselined = state.parse_baseline((repo / state.BASELINE).read_text())
    baselined['sections']['alpha.overview']['checked'] = {'release': '2.1.902', 'date': '2026-10-04'}
    (repo / state.BASELINE).write_text(state.dump_baseline(baselined))
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    settled(out, 'B1 | TOUCHES | alpha.overview | 14 | "Alpha uses `ALPHA_TOOL`" | "runs alpha batches" | moved',
            '2.1.902#2 | broken', '2.1.901 | none', '2.1.902 | none')
    v = packets.verify(load(world), tmp_path / 'v', [], out / packets.SETTLED)[0]
    result = settled(v, 'L14 | Alpha uses ALPHA_TOOL | CONFIRMED | tools.md:5 | "runs alpha batches" | -')
    assert not any(' advance ' in line for line in result.lines)
    assert f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902" in result.lines


def test_an_audit_ends_with_audited_unless_a_section_is_held(world, tmp_path):
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = packets.audit(load(world), tmp_path / 'a', 'alpha')
    result = settled(out, 'L14 | Alpha uses ALPHA_TOOL | CONFIRMED | tools.md:5 | "runs alpha batches" | -',
                     'alpha.reference | none')
    assert result.lines[0] == f'cc-guide settle: audit alpha, {out}'
    assert [line for line in result.lines if 'baseline' in line][:2] == [
        f"  {CLI} baseline rebaseline alpha 'tools › Tools' --head 2.1.902",
        f'  {CLI} baseline audited alpha --to 2.1.902']
    held = settled(out, 'L14 | Alpha uses ALPHA_TOOL | PARTIAL | tools.md:5 | "absent" | Partly.')
    assert not any('audited' in line for line in held.lines if line.startswith('  '))


def test_every_rebaseline_settle_prints_names_its_packets_head(world, tmp_path):
    '''Plan 49's decision D2: a check after a packet was built can refetch
    latest/, so each rebaseline settle prints, from a triage, a verify or an
    audit, ends with --head and the packet's head, and parses as cli.py
    reads it. The head is the packet's, never the latest fetch at settle
    time.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    t = triage(world, tmp_path)
    v = packets.verify(load(world), tmp_path / 'v', ['alpha.overview', 'alpha.reference'], None)[0]
    a = packets.audit(load(world), tmp_path / 'a', 'alpha')
    state.fetch_record(world[1]).write_text(json.dumps({'fetched_at': '2026-10-05T12:00:00+00:00',
                                                        'changelog_head': '2.1.903'}) + '\n')
    reviewed = ('L14 | Alpha uses ALPHA_TOOL | CONFIRMED | tools.md:5 | "runs alpha batches" | -',
                'alpha.reference | none')
    results = [settled(t, 'B1 | NOISE | - | - | - | "runs alpha batches" | a wording change', '2.1.901 | none',
                       '2.1.902 | none'), settled(v, *reviewed), settled(a, *reviewed)]
    printed = [line for r in results for line in r.lines if ' baseline rebaseline ' in line]
    assert len(printed) == 3
    for line in printed:
        words = shlex.split(line)
        args = cli.parser().parse_args(words[words.index('build/cc_guide/cli.py') + 1:])
        assert (args.action, args.group, args.refs, args.head) == ('rebaseline', 'alpha', ['tools › Tools'], '2.1.902')


# ---- files -------------------------------------------------------------------

def test_a_files_report_lists_contradictions_and_cites_the_file(world, tmp_path):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, report_grammar.FILES_ROW,
                     'hooks/gate.sh:3 | exits 0 always | alpha.overview | "Alpha uses `ALPHA_TOOL`" | contradicts',
                     'hooks/gate.sh:1 | a shell script | alpha.overview | "## 1. Alpha" | consistent',
                     'hooks/gate.sh:2 | the launchd PATH | alpha.overview | - | not covered')
    assert result.lines == [
        f'cc-guide settle: files hooks/gate.sh, {out}',
        'report: 1 consistent, 1 contradiction(s), 1 not covered, 0 unverified',
        'contradictions, to fix in hooks/gate.sh in the working tree:',
        '  hooks/gate.sh:3 (alpha.overview): exits 0 always (guide: "Alpha uses `ALPHA_TOOL`")',
        "owner's call, never applied:",
        '  hooks/gate.sh:2 (alpha.overview, not covered; a coverage gap?): the launchd PATH',
        'unverified, discarded:',
        'then, in this order (R8.8), once every contradiction is fixed in hooks/gate.sh, unless '
        'build/cc_guide/conformance.toml records it as a deviation, which stays as it is; for one you leave for the '
        'owner, settle again with --hold hooks/gate.sh, which skips its cite:',
        f'  {CLI} baseline cite hooks/gate.sh', f'  {CLI} lint', f'  {CONFORMANCE}']
    assert result.clean


def test_a_statement_that_opens_with_a_quote_still_parses(world, tmp_path):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, 'hooks/gate.sh:3 | "exit 0": it always succeeds | alpha.overview | "## 1. Alpha" | '
                          'consistent')
    assert result.lines[1] == 'report: 1 consistent, 0 contradiction(s), 0 not covered, 0 unverified'
    assert result.clean


@pytest.mark.parametrize('row', [
    # build/check_conformance.py:1130 in the 2026-10-20 files pass: the statement holds `||`, `|&` and `|`.
    'hooks/gate.sh:2 | separators are &&, ||, |&, ;, |, & and newline | alpha.overview | "## 1. Alpha" | consistent',
    # hooks/probe-readonly-guard.sh and commands/deferred.md in the same pass: a line range for one line.
    'hooks/gate.sh:1-3 | a shell script that exits 0 | alpha.overview | "## 1. Alpha" | consistent',
], ids=['pipes', 'range'])
def test_a_statement_with_pipes_or_a_line_range_still_parses(world, tmp_path, row):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, row)
    assert result.lines[1] == 'report: 1 consistent, 0 contradiction(s), 0 not covered, 0 unverified'
    assert f'  {CLI} baseline cite hooks/gate.sh' in result.lines
    assert result.clean


def test_a_contradiction_keeps_its_line_range_and_its_statements_pipes(world, tmp_path):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, 'hooks/gate.sh:2-3 | exits 0 || 1 | alpha.overview | "Alpha uses `ALPHA_TOOL`" | contradicts')
    assert '  hooks/gate.sh:2-3 (alpha.overview): exits 0 || 1 (guide: "Alpha uses `ALPHA_TOOL`")' in result.lines


@pytest.mark.parametrize('row', [
    'hooks/gate.sh:1 | a || b | beta.reference | "`BetaEvent` fires." | contradicts',  # no cited section follows
    'hooks/gate.sh:1- | a shell script | alpha.overview | "## 1. Alpha" | consistent',  # half a range
    'hooks/gate.sh:1-x | a shell script | alpha.overview | "## 1. Alpha" | consistent',
], ids=['uncited-section', 'half-range', 'word-range'])
def test_a_widened_statement_or_a_range_still_needs_the_rest_of_its_row(world, tmp_path, row):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, 'alpha.overview | none', row)
    assert f'  unparseable: {row}' in result.lines
    assert 'held, not cited: hooks/gate.sh: a discarded or unparseable row might have changed it' in result.lines


def test_a_discarded_contradiction_holds_the_file_uncited(world, tmp_path):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, 'hooks/gate.sh:3 | exits 0 | alpha.overview | "not in the guide" | contradicts',
                     'other/file.sh:1 | x | alpha.overview | "## 1. Alpha" | consistent')
    assert ('held, not cited: hooks/gate.sh: a discarded or unparseable row might have changed it; '
            'a cited section was left out') in result.lines
    assert not any('cite' in line for line in result.lines if line.startswith('  '))
    assert '  unparseable: other/file.sh:1 | x | alpha.overview | "## 1. Alpha" | consistent' in result.lines


CONSISTENT = 'hooks/gate.sh:1 | a shell script | alpha.overview | "## 1. Alpha" | consistent'


@pytest.mark.parametrize('extra, held', [
    ('hooks/gate.sh:3 | exits 0 | alpha.overview | "not in the guide" | contradicts', True),  # discarded contradicts
    ('hooks/gate.sh:3 | exits 0 | alpha.overview | "not in the guide" | consistent', False),  # discarded consistent
    ('alpha.overview | some', True),  # a none line that does not say none
    # agents/debugger.md in the 2026-10-20 files pass: prose is never read as none.
    ('alpha.overview | no other statement in the file rests on it: it sets no other field', True),
], ids=['discarded-contradicts', 'discarded-consistent', 'broken-none', 'prose-none'])
def test_each_files_hold_rule_alone_holds_the_file(world, tmp_path, extra, held):
    '''I3 (final review): a consistent row answers alpha.overview, so the
    rule under test is the only thing that holds the file.'''
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, CONSISTENT, extra)
    assert [line for line in result.lines if line.startswith(('held', f'  {CLI}'))] == (
        ['held, not cited: hooks/gate.sh: a discarded or unparseable row might have changed it', f'  {CLI} lint']
        if held else [f'  {CLI} baseline cite hooks/gate.sh', f'  {CLI} lint'])


def test_a_files_row_on_a_section_the_file_does_not_cite_holds_it(world, tmp_path):
    '''Second review, finding 8: a files review covers the cited sections
    only, so a row naming another section does not parse.'''
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    beta = 'hooks/gate.sh:1 | Beta contradicts | beta.reference | "`BetaEvent` fires." | contradicts'
    result = settled(out, 'alpha.overview | none', beta)
    assert f'  unparseable: {beta}' in result.lines
    assert 'held, not cited: hooks/gate.sh: a discarded or unparseable row might have changed it' in result.lines
    assert not any('cite' in line for line in result.lines if line.startswith('  '))


@pytest.mark.parametrize('rows', [(), ('No report could be produced.',)])
def test_a_cited_section_with_no_surviving_row_or_none_line_holds_the_file(world, tmp_path, rows):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    result = settled(out, *rows)
    assert 'left out (no surviving row, no none line): alpha.overview' in result.lines
    assert not any('cite' in line for line in result.lines if line.startswith('  '))
    assert not result.clean
    answered = settled(out, 'alpha.overview | none')
    assert f'  {CLI} baseline cite hooks/gate.sh' in answered.lines
    assert answered.clean


def test_a_not_covered_rows_quote_is_checked_when_given_and_hold_holds_the_file(world, tmp_path):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    bogus = 'hooks/gate.sh:2 | the launchd PATH | alpha.overview | "not in the guide" | not covered'
    result = settled(out, bogus, 'hooks/gate.sh:1 | a shell script | alpha.overview | "## 1. Alpha" | consistent')
    assert f'  quote not found, discarded: {bogus}' in result.lines
    assert f'  {CLI} baseline cite hooks/gate.sh' in result.lines
    held = settle.settle(out, hold=['hooks/gate.sh'])
    assert 'held, not cited: hooks/gate.sh: held by --hold' in held.lines
    assert [line for line in held.lines if line.startswith('  ')][-2:] == [f'  {CLI} lint', f'  {CONFORMANCE}']
    assert not any('cite' in line for line in held.lines if line.startswith('  '))
    with pytest.raises(state.SetupError) as err:
        settle.settle(out, hold=['alpha.overview'])
    assert str(err.value) == '--hold alpha.overview: a files packet holds only its file, hooks/gate.sh'


@pytest.mark.parametrize('old, new', [
    ('exit 0', 'exit 1'),  # a line the verifier never read
    ('alpha.overview @', 'alpha.overview beta.overview @'),  # a cited section the packet never sent
], ids=['a-line', 'a-cited-section'])
def test_a_file_changed_after_its_packet_was_built_is_held_uncited(world, tmp_path, old, new):
    '''2026-10-21: a 2026-10-20 files packet's copy of
    hooks/probe-readonly-guard.sh predated plan 58's change to 31 of its
    lines, and settle printed a cite for text no verifier read. The report
    itself is clean, so the exit stays 0, as with --hold.'''
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    gate = world[0] / 'hooks/gate.sh'
    gate.write_text(gate.read_text().replace(old, new))
    result = settled(out, CONSISTENT)
    assert 'held, not cited: hooks/gate.sh: the file changed after its packet was built' in result.lines
    assert not any('cite' in line for line in result.lines if line.startswith('  '))
    assert result.clean


def test_a_file_gone_after_its_packet_was_built_is_held_uncited(world, tmp_path):
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    (world[0] / 'hooks/gate.sh').unlink()
    result = settled(out, CONSISTENT)
    assert 'held, not cited: hooks/gate.sh: the file changed after its packet was built' in result.lines


def test_a_file_whose_citation_stamp_alone_changed_is_still_cited(world, tmp_path):
    '''`baseline cite` rewrites the stamp, so a settle after a cite still
    cites.'''
    out = packets.files(load(world), tmp_path / 'f', [])[0]
    gate = world[0] / 'hooks/gate.sh'
    gate.write_text(gate.read_text().replace('@2.1.899', '@2.1.901'))
    result = settled(out, CONSISTENT)
    assert f'  {CLI} baseline cite hooks/gate.sh' in result.lines
    assert not any(line.startswith('held') for line in result.lines)


# ---- files: covered files (spec B4, B6) ---------------------------------------

def skill_md(name):
    return f'---\nname: {name}\ndescription: Use when a fixture needs it.\n# cc-guide: alpha.overview @2.1.900\n---\n'


def skill_packet(world, tmp_path):
    '''Commits the demo skill into the world's repo, with each file that
    its citation covers (beside.md, references/a.md and references/deep/b.md)
    and two it does not (README.md, scripts/notes.md), and returns its files
    packet.'''
    write_tree(world[0], {
        'skills/demo/SKILL.md': skill_md('demo'), 'skills/demo/beside.md': 'skills/demo beside\n',
        'skills/demo/references/a.md': 'skills/demo a\n', 'skills/demo/references/deep/b.md': 'skills/demo b\n',
        'skills/demo/README.md': 'readme\n', 'skills/demo/scripts/notes.md': 'notes\n'})
    git(world[0], 'add', '-A')
    git(world[0], 'commit', '-qm', 'skill')
    return packets.files(load(world), tmp_path / 'f', ['skills/demo/SKILL.md'])[0]


SKILL_OK = ('skills/demo/SKILL.md:5 | a body | alpha.overview | "Alpha uses `ALPHA_TOOL`" | consistent',)


def test_settle_accepts_a_row_on_a_covered_file_and_discards_one_on_another_file(world, tmp_path):
    out = skill_packet(world, tmp_path)
    result = settled(out, *SKILL_OK,
                     'skills/demo/references/a.md:1 | uses ALPHA_TOOL | alpha.overview | "Alpha uses `ALPHA_TOOL`" | contradicts',
                     'skills/demo/other.md:1 | x | alpha.overview | "Alpha uses `ALPHA_TOOL`" | consistent')
    assert 'contradictions, to fix in skills/demo/SKILL.md or the covered file its row names in the working tree:' in result.lines
    assert '  skills/demo/references/a.md:1 (alpha.overview): uses ALPHA_TOOL (guide: "Alpha uses `ALPHA_TOOL`")' in result.lines
    assert any(line.startswith('  unparseable: skills/demo/other.md:1') for line in result.lines)


@pytest.mark.parametrize('move, path', [('change', 'skills/demo/references/a.md'), ('add', 'skills/demo/new.md'),
                                        ('remove', 'skills/demo/beside.md')])
def test_a_covered_file_that_moved_holds_the_citing_file(world, tmp_path, move, path):
    out = skill_packet(world, tmp_path)
    repo = world[0]
    if move == 'remove':
        git(repo, 'rm', '-q', path)
    else:
        write_tree(repo, {path: 'moved\n'})
        git(repo, 'add', path)
    result = settled(out, *SKILL_OK)
    assert (f'held, not cited: skills/demo/SKILL.md: covered files changed after its packet was built: {path}'
            in result.lines)
    assert not any(' baseline cite ' in line for line in result.lines)


def test_a_files_packet_without_covered_settles_as_before(world, tmp_path):
    '''Guard: passes at RED, and must still pass at GREEN.'''
    out = skill_packet(world, tmp_path)
    i = json.loads((out / packets.INDEX).read_text())
    del i['covered']
    (out / packets.INDEX).write_text(json.dumps(i))
    result = settled(out, *SKILL_OK)
    assert f'  {CLI} baseline cite skills/demo/SKILL.md' in result.lines
    assert not any(line.startswith('held') for line in result.lines)


# ---- files: covered files, the shapes each rule covers (spec B4) --------------

COVERED_ROW = 'skills/demo/references/a.md:1 | a | alpha.overview | "Alpha uses `ALPHA_TOOL`" | {}'
CLOSING = ('then, in this order (R8.8), once every contradiction is fixed in {}, unless build/cc_guide/conformance.toml '
           'records it as a deviation, which stays as it is; for one you leave for the owner, settle again with '
           '--hold skills/demo/SKILL.md, which skips its cite:')


def held_lines(result):
    return [line for line in result.lines if line.startswith('held')]


def test_a_row_names_the_citing_file_a_covered_file_or_neither_and_each_is_counted(world, tmp_path):
    '''The rule's three shapes in one report: the citing file and a covered
    file parse, whatever their verdict, and count toward the report line.'''
    out = skill_packet(world, tmp_path)
    result = settled(out, COVERED_ROW.format('consistent'),
                     'skills/demo/SKILL.md:5 | b | alpha.overview | "Alpha uses `ALPHA_TOOL`" | contradicts',
                     'skills/demo/references/deep/b.md:1 | c | alpha.overview | - | not covered',
                     'skills/demo/beside.md:1 | d | alpha.overview | "Alpha uses `ALPHA_TOOL`" | consistent')
    assert result.lines[1] == 'report: 2 consistent, 1 contradiction(s), 1 not covered, 0 unverified'
    assert '  skills/demo/SKILL.md:5 (alpha.overview): b (guide: "Alpha uses `ALPHA_TOOL`")' in result.lines
    assert ('  skills/demo/references/deep/b.md:1 (alpha.overview, not covered; a coverage gap?): c'
            in result.lines)
    assert held_lines(result) == [] and result.clean


@pytest.mark.parametrize('name', [
    'skills/demo/references/a.md.bak',  # a covered file's name with a suffix
    'skills/demo/references/a.m',  # a prefix of a covered file's name
    'skills/demo/references',  # the folder that holds one
    'skills/demo/references/b.md',  # a file beside a covered one
    'skills/demo/README.md',  # in the skill folder, but its citation does not cover it
    'skills/demo/scripts/notes.md',  # likewise
    'skills/other/references/a.md',  # another skill's file of the same name
    'skills/demo/SKILL.md.bak',  # the citing file's name with a suffix
])
def test_a_row_on_a_file_that_is_neither_the_citing_file_nor_covered_is_unparseable(world, tmp_path, name):
    '''Guard: passes at RED. A prefix, a suffix and a neighbor of a covered
    name never match.'''
    out = skill_packet(world, tmp_path)
    row = f'{name}:1 | x | alpha.overview | "Alpha uses `ALPHA_TOOL`" | consistent'
    result = settled(out, *SKILL_OK, row)
    assert f'  unparseable: {row}' in result.lines
    assert held_lines(result) == [
        'held, not cited: skills/demo/SKILL.md: a discarded or unparseable row might have changed it']


@pytest.mark.parametrize('shape', ['absent', 'empty'])
def test_a_packet_with_no_covered_files_names_only_the_citing_file(world, tmp_path, shape):
    '''Review focus 1: with `covered` absent (a packet made before covered
    files) or empty (a skill with none), both phrases read as they always
    did, and a row on another file is unparseable. Absent passes at RED.'''
    if shape == 'absent':
        out = skill_packet(world, tmp_path)
        i = json.loads((out / packets.INDEX).read_text())
        del i['covered']
        (out / packets.INDEX).write_text(json.dumps(i))
    else:
        write_tree(world[0], {'skills/demo/SKILL.md': skill_md('demo')})
        git(world[0], 'add', '-A')
        git(world[0], 'commit', '-qm', 'solo')
        (out,) = packets.files(load(world), tmp_path / 'f', ['skills/demo/SKILL.md'])
        assert json.loads((out / packets.INDEX).read_text())['covered'] == {}
    row = COVERED_ROW.format('contradicts')
    result = settled(out, *SKILL_OK, row)
    assert 'contradictions, to fix in skills/demo/SKILL.md in the working tree:' in result.lines
    assert CLOSING.format('skills/demo/SKILL.md') in result.lines
    assert f'  unparseable: {row}' in result.lines
    assert not any('covered file' in line for line in result.lines)


def test_a_skill_packet_with_covered_files_names_the_covered_file_in_both_phrases(world, tmp_path):
    out = skill_packet(world, tmp_path)
    result = settled(out, *SKILL_OK)
    assert 'contradictions, to fix in skills/demo/SKILL.md or the covered file its row names in the working tree:' \
        in result.lines
    assert CLOSING.format('skills/demo/SKILL.md or the covered file its row names') in result.lines


def test_a_clean_skill_report_cites_only_the_citing_file(world, tmp_path):
    out = skill_packet(world, tmp_path)
    result = settled(out, COVERED_ROW.format('consistent'),
                     'skills/demo/references/deep/b.md:1 | c | alpha.overview | "Alpha uses `ALPHA_TOOL`" | consistent')
    assert [line for line in result.lines if line.startswith('  ' + CLI)] == [
        f'  {CLI} baseline cite skills/demo/SKILL.md', f'  {CLI} lint']
    assert not any('covered/' in line or 'references/' in line for line in result.lines if ' cite ' in line)


def test_a_row_on_a_covered_file_alone_answers_its_section(world, tmp_path):
    out = skill_packet(world, tmp_path)
    result = settled(out, COVERED_ROW.format('consistent'))
    assert not any(line.startswith('left out') for line in result.lines)
    assert held_lines(result) == [] and result.clean


def test_a_covered_rows_quote_is_guide_text_and_a_quote_from_the_covered_file_is_discarded(world, tmp_path):
    out = skill_packet(world, tmp_path)
    row = 'skills/demo/references/a.md:1 | a | alpha.overview | "skills/demo a" | contradicts'  # the file's own text
    result = settled(out, *SKILL_OK, row)
    assert f'  quote not found, discarded: {row}' in result.lines
    assert held_lines(result) == [
        'held, not cited: skills/demo/SKILL.md: a discarded or unparseable row might have changed it']


def test_a_skill_whose_covered_files_did_not_move_is_cited(world, tmp_path):
    '''Guard: passes at RED. A file that is untracked, or that its citation
    does not cover, or that is rewritten with the same text, moves nothing.'''
    out = skill_packet(world, tmp_path)
    write_tree(world[0], {'skills/demo/README.md': 'edited\n', 'skills/demo/scripts/notes.md': 'edited\n',
                          'skills/demo/untracked.md': 'u\n', 'hooks/gate.sh': CITER + '# edited\n',
                          'skills/demo/beside.md': 'skills/demo beside\n'})
    result = settled(out, *SKILL_OK)
    assert held_lines(result) == []
    assert f'  {CLI} baseline cite skills/demo/SKILL.md' in result.lines


def test_the_files_that_moved_are_named_sorted_and_the_ones_that_did_not_are_not(world, tmp_path):
    out = skill_packet(world, tmp_path)
    repo = world[0]
    write_tree(repo, {'skills/demo/references/a.md': 'moved\n', 'skills/demo/aaa.md': 'new\n'})
    git(repo, 'add', '-A')
    git(repo, 'rm', '-q', 'skills/demo/beside.md')
    result = settled(out, *SKILL_OK)
    assert held_lines(result) == [
        'held, not cited: skills/demo/SKILL.md: covered files changed after its packet was built: '
        'skills/demo/aaa.md, skills/demo/beside.md, skills/demo/references/a.md']


def test_a_skill_that_gained_its_first_covered_file_is_held(world, tmp_path):
    '''The packet's `covered` is empty, and the checkout now covers a file.'''
    write_tree(world[0], {'skills/demo/SKILL.md': skill_md('demo')})
    git(world[0], 'add', '-A')
    git(world[0], 'commit', '-qm', 'solo')
    (out,) = packets.files(load(world), tmp_path / 'f', ['skills/demo/SKILL.md'])
    assert json.loads((out / packets.INDEX).read_text())['covered'] == {}
    write_tree(world[0], {'skills/demo/references/first.md': 'first\n'})
    git(world[0], 'add', '-A')
    result = settled(out, *SKILL_OK)
    assert held_lines(result) == ['held, not cited: skills/demo/SKILL.md: covered files changed after its packet '
                                  'was built: skills/demo/references/first.md']


def test_a_skill_that_lost_every_covered_file_is_held_naming_each(world, tmp_path):
    out = skill_packet(world, tmp_path)
    git(world[0], 'rm', '-q', '-r', 'skills/demo/references', 'skills/demo/beside.md')
    result = settled(out, *SKILL_OK)
    assert held_lines(result) == [
        'held, not cited: skills/demo/SKILL.md: covered files changed after its packet was built: '
        'skills/demo/beside.md, skills/demo/references/a.md, skills/demo/references/deep/b.md']


def test_a_covered_file_gone_from_disk_but_still_in_the_index_holds_the_citing_file(world, tmp_path):
    out = skill_packet(world, tmp_path)
    (world[0] / 'skills/demo/references/deep/b.md').unlink()
    result = settled(out, *SKILL_OK)
    assert held_lines(result) == ['held, not cited: skills/demo/SKILL.md: covered files changed after its packet '
                                  'was built: skills/demo/references/deep/b.md']


def test_a_covered_copy_gone_from_its_packet_holds_the_citing_file(world, tmp_path):
    out = skill_packet(world, tmp_path)
    (out / 'covered/beside.md').unlink()
    result = settled(out, *SKILL_OK)
    assert held_lines(result) == ['held, not cited: skills/demo/SKILL.md: covered files changed after its packet '
                                  'was built: skills/demo/beside.md']


def test_the_citing_file_and_a_covered_file_both_moving_give_both_reasons_in_order(world, tmp_path):
    out = skill_packet(world, tmp_path)
    skill = world[0] / 'skills/demo/SKILL.md'
    skill.write_text(skill.read_text() + 'a new line\n')
    (world[0] / 'skills/demo/beside.md').write_text('moved\n')
    result = settled(out, *SKILL_OK)
    assert held_lines(result) == [
        'held, not cited: skills/demo/SKILL.md: the file changed after its packet was built; covered files '
        'changed after its packet was built: skills/demo/beside.md']


def test_a_covered_file_that_is_not_utf8_stops_settle_with_its_name(world, tmp_path, capsys, monkeypatch):
    out = skill_packet(world, tmp_path)
    (world[0] / 'skills/demo/beside.md').write_bytes(b'\xff\xfe')
    (out / packets.REPORT).write_text('\n'.join(SKILL_OK) + '\n')
    with pytest.raises(state.SetupError) as err:
        settle.settle(out)
    assert 'skills/demo/beside.md' in str(err.value) and 'not UTF-8' in str(err.value)
    monkeypatch.setattr(cli, 'REPO', world[0])
    assert cli.main(['settle', str(out)]) == 2
    assert capsys.readouterr().err == f'cc-guide: {err.value}\n'


# ---- the CLI -----------------------------------------------------------------

def test_the_cli_exits_on_the_report_and_two_without_one(world, tmp_path, capsys):
    out = triage(world, tmp_path)
    assert cli.main(['settle', str(out)]) == 2
    assert capsys.readouterr() == ('', f"cc-guide: {out / 'report.md'}: not found; save the verifier's report as "
                                       'report.md in the packet\n')
    (out / packets.REPORT).write_text('2.1.901 | none\n2.1.902 | none\n')
    assert cli.main(['settle', str(out)]) == 0
    (out / packets.REPORT).write_text('2.1.901 | none\n')
    assert cli.main(['settle', str(out)]) == 1
    assert cli.main(['settle', str(tmp_path / 'nope')]) == 2
    capsys.readouterr()
    assert cli.main(['settle', str(out), '--hold', 'alpha.overview']) == 2
    assert capsys.readouterr() == ('', 'cc-guide: --hold goes with a verify, audit or files packet\n')


def test_a_packet_built_on_another_cache_names_it_in_every_command(world, tmp_path, docs_dir):
    '''CX-1 (Codex, final review): `--cache` is the root parser's option, so
    a packet records the cache it was built on, and every cli.py command
    settle prints names a cache other than the default before its
    subcommand. The default cache's commands, and a packet made before the
    key, name none.'''
    other = tmp_path / 'other'
    write_tree(state.snapshot_docs(other, FIXTURE_RELEASE), DOCS)
    prime_cache(other, docs_dir)
    batches = DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')
    write_tree(state.latest_docs(other), {'tools.md': batches})
    out = packets.triage(packets.load(state.Source(world[0]), other, NOW), tmp_path / 'p', '2.1.901', blocks=True)
    index = json.loads((out / packets.INDEX).read_text())
    assert index['cache'] == str(other.resolve())
    rows = ('B1 | NOISE | - | - | - | "runs alpha batches" | a wording change', '2.1.901 | none')
    named = f'{CLI} --cache {shlex.quote(str(other.resolve()))}'
    assert settled(out, *rows).lines[2:] == [
        'then, in this order (R8.8):',
        f"  {named} baseline rebaseline alpha 'tools › Tools' --head 2.1.902",
        f'  {named} baseline triaged --from {out}',
        f'  {named} baseline stamp', f'  {named} lint', f'  {CONFORMANCE}',
        f'next range, once these commands are run: {named} packets --triage --through 2.1.902']
    words = shlex.split(settled(out, *rows).lines[4])
    args = cli.parser().parse_args(words[words.index('build/cc_guide/cli.py') + 1:])
    assert (args.cache, args.command, args.action, args.settled) == (other.resolve(), 'baseline', 'triaged', out)
    v = packets.verify(packets.load(state.Source(world[0]), other, NOW), tmp_path / 'v', ['alpha.overview'], None)[0]
    assert [line for line in settled(v, GOOD).lines if line.startswith('  ') and 'cli.py' in line] == [
        f'  {named} baseline accept alpha.overview --substantive   # only the sections you changed',
        f"  {named} baseline rebaseline alpha 'tools › Tools' --head 2.1.902", f'  {named} baseline stamp',
        f'  {named} lint']
    (out / packets.INDEX).write_text(json.dumps({key: value for key, value in index.items() if key != 'cache'}))
    assert not any('--cache' in line for line in settled(out, *rows).lines)
    latest(world, {'tools.md': batches})
    default = packets.triage(load(world), tmp_path / 'd', '2.1.901', blocks=True)
    assert json.loads((default / packets.INDEX).read_text())['cache'] == str(state.default_cache().resolve())
    assert not any('--cache' in line for line in settled(default, *rows).lines)


# ---- ADVANCES rows (upkeep spec section 2) ----------------------------------

COVERED = ('2.1.901 | none', '2.1.902 | none')
CRASH = 'ADVANCES | 2.1.902#2 | hooks/gate.sh | "Fixed a crash" | the gate could drop its crash workaround'
KEPT = {'release': '2.1.902', 'item': '2.1.902#2', 'artifact': 'hooks/gate.sh',
        'line': 'the gate could drop its crash workaround'}


def test_a_verified_advances_row_reaches_settled_json(world, tmp_path):
    out = triage(world, tmp_path)
    # a repeated (item, artifact) is kept once
    result = settled(out, report_grammar.ADVANCES_ROW, CRASH, CRASH.replace('drop its', 'shed its'), *COVERED)
    saved = json.loads((out / packets.SETTLED).read_text())
    assert saved['advances'] == [KEPT]
    assert (saved['triaged_to'], saved['pending']) == ('2.1.902', [])
    assert 'ADVANCES 2.1.902#2 -> hooks/gate.sh: the gate could drop its crash workaround' in result.lines
    assert not any(line.startswith(('  ADVANCES unverified', '  unparseable')) for line in result.lines)
    assert result.lines[1].startswith('report: 0 item(s) answered, 2 of 2 release(s) covered; 0 quote(s) not found')
    assert result.clean


def test_an_advances_row_whose_quote_holds_a_pipe_is_kept(world, tmp_path):
    latest(world, {'changelog.md': CHANGELOG_TEXT.replace('Fixed a crash in', 'Fixed a crash | in')})
    out = triage(world, tmp_path)
    result = settled(out, 'ADVANCES | 2.1.902#2 | hooks/gate.sh | "a crash | in" | why', *COVERED)
    assert json.loads((out / packets.SETTLED).read_text())['advances'] == [KEPT | {'line': 'why'}]
    assert result.clean


@pytest.mark.parametrize('artifact', ['agents/new.md', 'agents/gone.md', 'hooks', 'hooks/'])
def test_an_advances_row_naming_an_untracked_file_is_unverified_and_holds_nothing(world, tmp_path, artifact):
    write_tree(world[0], {'agents/new.md': 'untracked\n'})
    out = triage(world, tmp_path)
    row = CRASH.replace('hooks/gate.sh', artifact)
    result = settled(out, row, *COVERED)
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['advances'], saved['pending'], saved['triaged_to'], saved['held']) == ([], [], '2.1.902', [])
    assert f'  ADVANCES unverified: {row}' in result.lines
    assert not any(line.startswith(('UNSURE', 'owner', 'pending')) for line in result.lines)
    assert not result.clean


@pytest.mark.parametrize('row', [
    # the quote is another bullet's
    'ADVANCES | 2.1.902#2 | hooks/gate.sh | "Changed how" | why',
    # no quote
    'ADVANCES | 2.1.902#2 | hooks/gate.sh | - | why',
    # not a bullet in the packet: a block, a bullet out of range, a release
    'ADVANCES | B1 | hooks/gate.sh | "Fixed a crash" | why',
    'ADVANCES | 2.1.902#3 | hooks/gate.sh | "Fixed a crash" | why',
    'ADVANCES | 2.1.902 | hooks/gate.sh | "Fixed a crash" | why',
    # no why, and a row with too few fields
    'ADVANCES | 2.1.902#2 | hooks/gate.sh | "Fixed a crash" | -',
    'ADVANCES | 2.1.902#2 | hooks/gate.sh',
])
def test_an_advances_row_whose_quote_is_missing_is_unverified(world, tmp_path, row):
    out = triage(world, tmp_path)
    result = settled(out, row, *COVERED)
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['advances'], saved['pending'], saved['triaged_to']) == ([], [], '2.1.902')
    assert f'  ADVANCES unverified: {row}' in result.lines
    assert not any(line.startswith(('UNSURE', 'owner', 'pending')) for line in result.lines)
    assert not result.clean


def test_a_replay_packet_settles_with_no_commands(world, tmp_path):
    '''A replay reads releases triage has read already: its settle prints
    the rows and the ADVANCES lines it kept, records nothing and writes no
    settled.json, so `baseline triaged --from` cannot take it.'''
    repo = world[0]
    s = state.parse_baseline((repo / state.BASELINE).read_text())
    s['triaged'] = {'release': '2.1.902', 'date': '2026-10-02'}
    (repo / state.BASELINE).write_text(state.dump_baseline(s))
    out = packets.triage(load(world), tmp_path / 'p', None, replay=['2.1.902'])
    assert json.loads((out / packets.INDEX).read_text())['replay'] is True
    result = settled(out, CRASH, '2.1.902#1 | TOUCHES | beta.overview | 1 | - | "Changed how" | why',
                     '2.1.902 | beta.overview')
    assert 'ADVANCES 2.1.902#2 -> hooks/gate.sh: the gate could drop its crash workaround' in result.lines
    assert any(line.startswith('UNSURE or TOUCHES beta.overview') for line in result.lines)
    assert not any(CLI in line or CONFORMANCE in line for line in result.lines)
    assert not (out / packets.SETTLED).exists()
    assert result.lines[-1] == 'replay: no commands, and no settled.json; it records nothing'


@pytest.mark.parametrize('artifact', ['../outside.md', '/etc/hosts'])
def test_an_advances_row_naming_a_path_outside_the_repo_is_unverified(world, tmp_path, artifact):
    '''git refuses such a path: settle lists the row and goes on.'''
    out = triage(world, tmp_path)
    row = CRASH.replace('hooks/gate.sh', artifact)
    result = settled(out, row, *COVERED)
    assert json.loads((out / packets.SETTLED).read_text())['advances'] == []
    assert f'  ADVANCES unverified: {row}' in result.lines and not result.clean


def test_an_advances_row_is_read_in_any_letter_case(world, tmp_path):
    out = triage(world, tmp_path)
    settled(out, CRASH.replace('ADVANCES', 'Advances', 1), *COVERED)
    assert json.loads((out / packets.SETTLED).read_text())['advances'] == [KEPT]


def test_one_bullet_can_be_both_touches_and_advances(world, tmp_path):
    '''upkeep spec section 2: the two verdicts are independent.'''
    out = triage(world, tmp_path)
    touches = '2.1.902#2 | TOUCHES | alpha.overview | 14 | "Alpha uses" | "Fixed a crash" | the fix changes alpha'
    result = settled(out, touches, CRASH, '2.1.901 | none', '2.1.902 | alpha.overview')
    saved = json.loads((out / packets.SETTLED).read_text())
    assert (saved['pending'], saved['advances']) == (['alpha.overview'], [KEPT])
    assert result.lines[1].startswith('report: 1 item(s) answered')
    assert result.clean


def test_a_kept_advances_row_carries_its_own_bullets_release(world, tmp_path):
    out = triage(world, tmp_path)
    settled(out, 'ADVANCES | 2.1.901#1 | hooks/gate.sh | "Added `ALPHA_ENV`" | the gate could read it', *COVERED)
    assert json.loads((out / packets.SETTLED).read_text())['advances'] == [
        {'release': '2.1.901', 'item': '2.1.901#1', 'artifact': 'hooks/gate.sh', 'line': 'the gate could read it'}]


def test_an_advances_row_on_a_block_in_the_packet_is_unverified(world, tmp_path):
    '''A block gets no ADVANCES row, even when its quote is in its text.'''
    latest(world, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    out = triage(world, tmp_path)
    row = 'ADVANCES | B1 | hooks/gate.sh | "runs alpha batches" | why'
    result = settled(out, 'B1 | NOISE | - | - | - | "runs alpha batches" | a wording change', row, *COVERED)
    assert json.loads((out / packets.SETTLED).read_text())['advances'] == []
    assert f'  ADVANCES unverified: {row}' in result.lines and not result.clean
