'''Tests for check.py: compare, the changelog, every due rule, the fetch gate,
the report with its citing files and stale backlog, and exit codes (drift
spec R6, R12.3's row fixture).'''
import http.client
import json
import os
import pathlib
import shutil
import time
import urllib.error
from datetime import date, datetime, timezone

import pytest

import blocks
import check
import docs
import probes
import state
from cc_fixtures import (DOCS, ENV_PAGE, FIXTURE_CONFORMANCE, GUIDE_PATH, MANIFEST_TOML, docs_dir, drift_repo,  # noqa: F401
                         fixture_repo, fixture_snapshot, fixture_state, git, guide_text, isolated_home, prime_cache,
                         write_tree)

MANIFEST = state.parse_manifest(MANIFEST_TOML)
TERMS = state.group_terms(MANIFEST, guide_text())
ENV = 'Environment variables'
NOW = datetime(2026, 10, 4, 12, 0, tzinfo=timezone.utc)
URLS = {docs.page_url(p, MANIFEST.sources): docs.page_file(p) for p in MANIFEST.pages()}
URLS.update({MANIFEST.sources['changelog']: 'changelog.md', MANIFEST.sources['llms']: 'llms.txt'})


def offline(folder):
    return check.offline_docs(MANIFEST, folder)


def findings(folder, s=None, terms=TERMS, snapshot=fixture_snapshot):
    found, deselected = check.compare(MANIFEST, s or fixture_state(folder), terms, offline(folder), snapshot)
    return [(f.group, f.kind, f.ref(), f.candidates) for f in found], deselected


def test_unchanged_docs_give_no_findings(docs_dir):
    assert findings(docs_dir) == ([], {'alpha': [], 'beta': []})


def test_changed_missing_and_new_blocks_name_their_candidate_sections(tmp_path, docs_dir):
    s = fixture_state(docs_dir)
    write_tree(docs_dir, {'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')
                          .replace('## Options', '## Flags'),
                          'events.md': DOCS['events.md'] + '## Retry\n\nRetries reuse `BetaEvent`.\n'})
    assert findings(docs_dir, s)[0] == [
        ('alpha', 'changed', 'tools › Tools', ['alpha.overview']),
        ('alpha', 'missing', 'tools › Tools › Options', ['alpha.overview', 'alpha.reference']),
        ('alpha', 'missing', 'tools › Tools › Options › `--fast`', ['alpha.overview', 'alpha.reference']),
        ('alpha', 'new', 'tools › Tools › Flags', ['alpha.overview', 'alpha.reference']),
        ('alpha', 'new', 'tools › Tools › Flags › `--fast`', ['alpha.overview', 'alpha.reference']),
        ('beta', 'new', 'events › Events › Retry', ['beta.reference']),
    ]


def test_a_missing_block_is_named_from_its_snapshot_else_by_its_key_hash(docs_dir):
    '''R2.3 commits block keys only as hashes, so a block gone from the page
    is named by reading its key back from the page's snapshot. Without one it
    goes by its key hash, which rebaseline takes as a ref too.'''
    s = fixture_state(docs_dir)
    write_tree(docs_dir, {'events.md': DOCS['events.md'].replace('## Payload', '## Body')})
    body = ('beta', 'new', 'events › Events › Body', ['beta.overview'])
    gone = ['beta.overview', 'beta.reference']
    assert findings(docs_dir, s)[0] == [('beta', 'missing', 'events › Events › Payload', gone), body]
    payload = blocks.key_hash('Events › Payload')
    unnamed = ('beta', 'missing', 'events › ' + payload, gone)
    assert findings(docs_dir, s, snapshot=state.no_snapshot)[0] == [unnamed, body]
    # A hash names no term, even when a term happens to be hex digits of it.
    hex_term = dict(TERMS, beta={**TERMS['beta'], 'beta.overview': TERMS['beta']['beta.overview'] | {payload[:6]}})
    assert findings(docs_dir, s, hex_term, state.no_snapshot)[0] == [unnamed, body]


def test_each_block_finding_carries_its_key_hash(docs_dir):
    '''A packet reads a missing block's baselined text by key hash, which a
    name read back from a snapshot does not carry when the snapshot is gone.'''
    s = fixture_state(docs_dir)
    write_tree(docs_dir, {'events.md': DOCS['events.md'].replace('## Payload', '## Body').replace('on beta', 'on all')})
    found, _ = check.compare(MANIFEST, s, TERMS, offline(docs_dir), state.no_snapshot)
    assert [(f.kind, f.key_hash) for f in found] == [
        ('changed', blocks.key_hash('Events')), ('missing', blocks.key_hash('Events › Payload')),
        ('new', blocks.key_hash('Events › Body'))]
    (docs_dir / 'events.md').unlink()
    found, _ = check.compare(MANIFEST, s, TERMS, offline(docs_dir), state.no_snapshot)
    assert [(f.kind, f.key_hash) for f in found] == [('missing-page', None)]


def test_deselection_is_informational_only_while_the_block_is_unchanged(docs_dir):
    '''R3.7: a baselined block its group's terms no longer select is
    deselected only while its text is unchanged. A docs edit that drops a
    block's last watched term is a finding: changed when the term was in the
    block's text, missing when it was in its key.'''
    s = fixture_state(docs_dir)
    rates = 'platform:pricing › Rates'
    # The guide drops `BetaEvent`, the only beta term in Rates' text.
    unwatched = state.group_terms(MANIFEST, guide_text().replace('`BetaEvent` fires.', 'It fires.'))
    assert findings(docs_dir, s, unwatched) == ([], {'alpha': [], 'beta': [rates]})
    # The docs drop it instead, then both do.
    write_tree(docs_dir, {'platform_pricing.md': DOCS['platform_pricing.md']
                          .replace('with `BetaEvent`', 'with demand')})
    changed = ([('beta', 'changed', rates, ['beta.overview', 'beta.reference'])], {'alpha': [], 'beta': []})
    assert findings(docs_dir, s) == changed
    assert findings(docs_dir, s, unwatched) == changed
    # A row renamed off its term leaves its old key missing.
    write_tree(docs_dir, {'platform_pricing.md': DOCS['platform_pricing.md'],
                          'env-vars.md': ENV_PAGE.replace('see [events](/docs/en/events)', 'see events')
                          .replace('| `BETA_ENV` |', '| `GAMMA_ENV` |')})
    assert findings(docs_dir, s)[0] == [('beta', 'missing', f'env-vars › {ENV} › `BETA_ENV`', ['beta.overview'])]


def test_a_baselined_page_its_group_no_longer_maps_is_deselected(docs_dir):
    '''Until a full rebaseline drops it, the page's blocks are informational,
    named from its snapshot.'''
    s = fixture_state(docs_dir)
    s['groups']['beta']['blocks']['tools'] = s['groups']['alpha']['blocks']['tools']
    s['groups']['beta']['snapshot']['tools'] = '2.1.900'
    assert findings(docs_dir, s) == ([], {'alpha': [], 'beta': [
        'tools › Tools', 'tools › Tools › Options', 'tools › Tools › Options › `--fast`']})


def test_a_page_missing_from_llms_or_the_docs_is_one_finding(docs_dir):
    s = fixture_state(docs_dir)
    write_tree(docs_dir, {'llms.txt': DOCS['llms.txt'].replace('/tools.md', '/tools-moved.md')})
    (docs_dir / 'platform_pricing.md').unlink()
    assert findings(docs_dir, s)[0] == [
        ('alpha', 'missing-page', 'tools', ['alpha.overview', 'alpha.reference']),
        ('beta', 'missing-page', 'platform:pricing', ['beta.overview', 'beta.reference'])]


def test_editing_one_row_flags_only_the_groups_whose_terms_match_it(docs_dir):
    '''R12.3's row fixture: env-vars is a terms page of both groups.'''
    s = fixture_state(docs_dir)
    write_tree(docs_dir, {'env-vars.md': ENV_PAGE.replace('Turns on beta;', 'Turns on beta at once;')})
    assert findings(docs_dir, s)[0] == [
        ('beta', 'changed', f'env-vars › {ENV} › `BETA_ENV`', ['beta.overview'])]
    write_tree(docs_dir, {'env-vars.md': ENV_PAGE.replace('Turns on alpha.', 'Turns alpha off.')})
    assert findings(docs_dir, s)[0] == [
        ('alpha', 'changed', f'env-vars › {ENV} › `ALPHA_ENV`', ['alpha.reference'])]


def test_untriaged_lists_the_releases_after_the_cursor():
    s = {'triaged': {'release': '2.1.900', 'date': '2026-09-02'}}
    assert check.untriaged(s, releases('2.1.902', '2.1.901', '2.1.900')) == ['2.1.901', '2.1.902']
    s['triaged']['release'] = '2.1.902'
    assert check.untriaged(s, releases('2.1.902', '2.1.901', '2.1.900')) == []


def test_untriaged_reads_the_cursor_not_any_sections_checked(docs_dir):
    s = fixture_state(docs_dir)
    s['triaged'] = {'release': '2.1.901', 'date': '2026-09-20'}
    releases = docs.parse_changelog(DOCS['changelog.md'])
    assert check.untriaged(s, releases) == ['2.1.902']
    notes = check.release_notes(releases, {'2.1.901', '2.1.902'}, TERMS)
    assert list(notes) == ['2.1.901', '2.1.902']
    assert notes['2.1.902']['bullets'] == [
        {'text': 'Changed how `BETA_ENV` is read', 'hints': ['beta.overview']},
        {'text': 'Fixed a crash in the fixture tool', 'hints': []}]


@pytest.mark.parametrize('today, due', [(date(2026, 9, 8), False), (date(2026, 9, 9), True)])
def test_the_changelog_batch_is_due_a_week_after_the_last_triage(docs_dir, today, due):
    '''The fixture's triage cursor is 2.1.900 on 2026-09-02. Each section's
    `checked`, here 2.1.901 on 2026-08-01, no longer counts, nor do the
    changelog's own dates (2.1.901 on 2026-09-20): the page stopped giving
    them on 2026-10-20 (owner, 2026-10-20).'''
    s = fixture_state(docs_dir)
    for section in s['sections'].values():
        section['checked'] = {'release': '2.1.901', 'date': '2026-08-01'}
    releases = docs.parse_changelog(DOCS['changelog.md'])
    assert check.due_changelog(s, releases, 7, today) == {
        'releases': 2, 'oldest': '2.1.901', 'last_triage': '2026-09-02', 'due_from': '2026-09-09', 'due': due}


def test_the_batch_clock_is_the_triage_cursors_date(docs_dir):
    '''Each section stays checked at 2.1.900 on 2026-09-02: only the
    cursor counts.'''
    s = fixture_state(docs_dir)
    s['triaged'] = {'release': '2.1.901', 'date': '2026-09-12'}
    assert check.due_changelog(s, docs.parse_changelog(DOCS['changelog.md']), 7, date(2026, 9, 18)) == {
        'releases': 1, 'oldest': '2.1.902', 'last_triage': '2026-09-12', 'due_from': '2026-09-19', 'due': False}


def test_nothing_after_the_cursor_means_no_batch(docs_dir):
    s = fixture_state(docs_dir)
    s['triaged'] = {'release': '2.1.902', 'date': '2026-10-04'}
    assert check.due_changelog(s, docs.parse_changelog(DOCS['changelog.md']), 7, date(2026, 12, 1)) is None


def rows(*specs):
    return [state.ProbeRow(date.fromisoformat(d), v, 'p1', o) for d, v, o in specs]


@pytest.mark.parametrize('history, why', [
    ([], None),
    ([('2026-10-01', '2.1.902', 'PASS')], None),
    ([('2026-10-01', '2.1.902', 'DIVERGES')], 'DIVERGES with no later PASS'),
    ([('2026-10-01', '2.1.902', 'DIVERGES'), ('2026-10-02', '2.1.902', 'ERROR')], 'DIVERGES with no later PASS'),
    ([('2026-10-01', '2.1.902', 'DIVERGES'), ('2026-10-02', '2.1.902', 'PASS')], None),
    # R10.5: ERROR is never a pass, so it stays unsettled until a later PASS (the probe registry's gaps, part a).
    ([('2026-10-01', '2.1.902', 'ERROR')], 'ERROR with no later PASS'),
    ([('2026-10-01', '2.1.902', 'PASS'), ('2026-10-02', '2.1.902', 'ERROR')], 'ERROR with no later PASS'),
    ([('2026-10-01', '2.1.902', 'ERROR'), ('2026-10-02', '2.1.902', 'PASS')], None),
])
def test_a_probe_is_unsettled_by_a_diverges_or_an_error_with_no_later_pass(history, why):
    manifest = MANIFEST._replace(probes={'p1': (['beta.reference'], [])})
    got = check.unsettled(manifest, rows(*history), ['p1'])
    assert got == ([] if why is None else [{'probe': 'p1', 'why': why}])


def test_unsettled_reads_only_the_named_probes():
    manifest = MANIFEST._replace(probes={'p1': (['beta.reference'], []), 'p2': (['beta.reference'], [])})
    both = rows(('2026-10-01', '2.1.902', 'DIVERGES')) + [state.ProbeRow(date(2026, 10, 1), '2.1.902', 'p2', 'ERROR')]
    assert check.unsettled(manifest, both, ['p2']) == [{'probe': 'p2', 'why': 'ERROR with no later PASS'}]
    assert check.unsettled(manifest, both, []) == []


def test_a_later_diverges_or_error_row_makes_a_passed_guard_due_again():
    manifest = MANIFEST._replace(probes={'g1': (['beta.reference'], []), 'g2': (['beta.reference'], [])},
                                 guards=('g1', 'g2'))
    day = date(2026, 10, 1)
    log = [state.ProbeRow(day, '2.1.902', 'g1', 'PASS'), state.ProbeRow(day, '2.1.902', 'g1', 'DIVERGES'),
           state.ProbeRow(day, '2.1.902', 'g2', 'ERROR'), state.ProbeRow(day, '2.1.902', 'g2', 'PASS')]
    assert check.guards_due(manifest, log, '2.1.902') == ['g1']
    log.append(state.ProbeRow(day, '2.1.902', 'g1', 'PASS'))
    log.append(state.ProbeRow(day, '2.1.902', 'g2', 'DIVERGES'))
    assert check.guards_due(manifest, log, '2.1.902') == ['g2']


def test_guards_are_due_until_a_pass_row_at_that_version():
    manifest = MANIFEST._replace(probes={'g1': (['beta.reference'], []), 'g2': (['beta.reference'], []),
                                         'p3': (['beta.reference'], [])}, guards=('g1', 'g2'))
    log = [state.ProbeRow(date(2026, 10, 1), '2.1.902', 'g1', 'PASS'),
           state.ProbeRow(date(2026, 10, 1), '2.1.902', 'g2', 'DIVERGES'),
           state.ProbeRow(date(2026, 10, 1), '2.1.901', 'g1', 'PASS')]
    assert check.guards_due(manifest, log, '2.1.902') == ['g2']
    assert check.guards_due(manifest, log, '2.1.903') == ['g1', 'g2']
    assert check.guards_due(MANIFEST, log, '2.1.903') == []


def test_the_next_audit_targets_the_group_with_the_oldest_audit(docs_dir):
    s = fixture_state(docs_dir)
    assert check.next_audit(MANIFEST, s) == 'alpha'
    for sid in ('alpha.overview', 'alpha.reference'):
        s['sections'][sid]['audited'] = {'release': '2.1.902', 'date': '2026-10-02'}
    assert check.next_audit(MANIFEST, s) == 'beta'


def releases(*labels):
    return [docs.Release(label, []) for label in labels]


def test_a_move_is_due_only_after_the_cap_and_with_a_newer_release():
    s = {'reference': {'release': '2.1.900', 'date': '2026-12-10'}}
    rel = releases('2.1.902', '2.1.901', '2.1.900')
    assert check.due_move(s, rel, 30, date(2027, 1, 8))['due'] is False
    assert check.due_move(s, rel, 30, date(2027, 1, 9)) == {
        'reference': '2.1.900', 'ahead': 2, 'due_from': '2027-01-09', 'due': True}
    assert check.due_move(s, releases('2.1.900'), 30, date(2027, 3, 1)) == {
        'reference': '2.1.900', 'ahead': 0, 'due_from': '2027-01-09', 'due': False}


def test_http_get_retries_once_and_reports_any_other_failure(monkeypatch):
    '''R6.4: a 30-second timeout, one retry and the tool's User-Agent. A 404
    is an answer; any other failure ends as a FetchError.'''
    url = 'https://docs.example.invalid/en/tools.md'
    sent, outcomes = [], []

    class Response:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return b'body'

    def urlopen(request, timeout):
        sent.append((request.full_url, request.get_header('User-agent'), timeout))
        outcome = outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(check.urllib.request, 'urlopen', urlopen)
    outcomes[:] = [urllib.error.HTTPError(url, 404, 'Not Found', {}, None)]
    assert check.http_get(url) == (404, b'')
    outcomes[:] = [http.client.IncompleteRead(b'par'), Response()]
    assert check.http_get(url) == (200, b'body')
    outcomes[:] = [urllib.error.HTTPError(url, 503, 'Unavailable', {}, None), http.client.IncompleteRead(b'')]
    with pytest.raises(check.FetchError) as err:
        check.http_get(url)
    assert str(err.value) == f'{url}: IncompleteRead(0 bytes read)'
    outcomes[:] = [http.client.IncompleteRead(b''), urllib.error.HTTPError(url, 500, 'Server Error', {}, None)]
    with pytest.raises(check.FetchError) as err:
        check.http_get(url)
    assert str(err.value) == f'{url}: HTTP 500'
    assert sent == [(url, 'agent-skills-cc-guide/1 (Claude Code docs drift check)', 30)] * 7


def serving(folder, log=None, fail=(), codes=None):
    '''A fake fetch serving folder's files by URL; unknown URLs are 404, and
    a URL in `codes` answers with its status and no body.'''
    def fetch(url):
        if log is not None:
            log.append(url)
        if url in fail:
            raise check.FetchError(f'{url}: timed out')
        if codes and url in codes:
            return codes[url], b''
        path = folder / URLS.get(url, 'absent')
        return (200, path.read_bytes()) if path.is_file() else (404, b'')
    return fetch


def test_the_fetch_gate_refetches_every_page_only_when_the_head_moves(tmp_path, docs_dir):
    cache, log = tmp_path / 'cache', []
    check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert len(log) == 2 + len(MANIFEST.pages())
    assert json.loads((cache / 'latest' / 'fetch.json').read_text())['changelog_head'] == '2.1.902'
    log.clear()
    (state.latest_docs(cache) / 'events.md').unlink()
    check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert log == [MANIFEST.sources['changelog'], MANIFEST.sources['llms'],
                   docs.page_url('events', MANIFEST.sources)]
    log.clear()
    write_tree(docs_dir, {'changelog.md': DOCS['changelog.md'].replace(
        '<Update label="2.1.902"', '<Update label="2.1.903" description="October 3, 2026">\n</Update>\n'
        '<Update label="2.1.902"')})
    check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert len(log) == 2 + len(MANIFEST.pages())


def test_a_page_unmapped_by_a_head_move_is_refetched_when_mapped_again(tmp_path, docs_dir):
    '''R6.3: runs on main and on --worktree share one cache with different manifests, so a
    page left unmapped by a head move must not come back as current, with the old head's text.'''
    cache, log = tmp_path / 'cache', []
    narrow = state.parse_manifest(MANIFEST_TOML.replace("'env-vars', 'platform:pricing'", "'env-vars'"))
    check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    cached = cache / state.LATEST / 'docs' / 'platform_pricing.md'  # through the link: the swap keeps gen 1
    assert cached.is_file()
    head_b = DOCS['changelog.md'].replace(
        '<Update label="2.1.902"', '<Update label="2.1.903" description="October 3, 2026">\n</Update>\n'
        '<Update label="2.1.902"')
    write_tree(docs_dir, {'changelog.md': head_b, 'platform_pricing.md': 'Pricing text at head B.\n'})
    check.live_docs(narrow, cache, serving(docs_dir, log), NOW)
    assert not cached.exists()
    assert (state.latest_docs(cache) / 'changelog.md').is_file()
    log.clear()
    got = check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert log == [MANIFEST.sources['changelog'], MANIFEST.sources['llms'],
                   docs.page_url('platform:pricing', MANIFEST.sources)]
    assert got.pages['platform:pricing'] == 'Pricing text at head B.\n'


HEAD_903 = DOCS['changelog.md'].replace(
    '<Update label="2.1.902"', '<Update label="2.1.903" description="October 3, 2026">\n</Update>\n'
    '<Update label="2.1.902"')
LOG_HEAD_ONLY = [MANIFEST.sources['changelog'], MANIFEST.sources['llms']]


def snapshot_of(root):
    '''Every file under root, by relative path, with its bytes.'''
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob('*') if p.is_file()}


def generations(cache):
    return sorted(p.name for p in cache.iterdir() if p.name.startswith(state.GENERATION_PREFIX))


def test_a_check_that_fails_partway_leaves_latest_as_it_was(tmp_path, docs_dir):
    '''Plan 49's final-review question O3: rebaseline --head trusts
    fetch.json's head to name the pages beside it. A run builds its pages in
    a generation of its own, so one that dies partway leaves latest naming
    the older pages and head, and leaves no folder behind. The next run,
    seeing the changelog head differ, refetches every page.'''
    cache, log = tmp_path / 'cache', []
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    before = state.latest_dir(cache)
    files_before = snapshot_of(before)
    write_tree(docs_dir, {'changelog.md': HEAD_903,
                          'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    env_vars, good = docs.page_url('env-vars', MANIFEST.sources), serving(docs_dir)

    def disk_full(url):
        if url == env_vars:
            raise OSError('disk full')  # not a FetchError, so it escapes live_docs
        return good(url)
    with pytest.raises(OSError, match='disk full'):
        check.live_docs(MANIFEST, cache, disk_full, NOW)
    assert state.latest_dir(cache) == before
    assert snapshot_of(before) == files_before
    assert state.read_fetch(cache)['changelog_head'] == '2.1.902'
    assert [p.name for p in cache.iterdir() if p.name.startswith(state.GENERATION_PREFIX)] == [before.name]
    check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert len(log) == 2 + len(MANIFEST.pages())
    assert state.read_fetch(cache)['changelog_head'] == '2.1.903'
    assert 'runs alpha batches' in (state.latest_docs(cache) / 'tools.md').read_text()


def test_latest_is_a_symlink_to_a_generation_holding_docs_and_its_record(tmp_path, docs_dir):
    '''D3: latest is a relative link to a generation folder in the cache,
    which holds docs/ and fetch.json, so one os.replace swaps both at once.'''
    cache = tmp_path / 'cache'
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    link = cache / state.LATEST
    assert link.is_symlink() and not os.readlink(link).startswith('/')
    assert state.fetch_record(cache).parent == state.latest_docs(cache).parent == state.latest_dir(cache)
    assert state.latest_dir(cache) == cache / os.readlink(link)
    assert os.readlink(link).startswith(state.GENERATION_PREFIX)
    assert sorted(p.name for p in state.latest_docs(cache).iterdir()) == sorted(DOCS)
    assert state.read_fetch(cache) == {'fetched_at': '2026-10-04T12:00:00+00:00', 'changelog_head': '2.1.902'}


def test_an_unchanged_head_seeds_the_generation_from_the_current_one(tmp_path, docs_dir):
    '''D4: at an unchanged head, the new generation starts as a copy of the
    current one, so only the changelog and llms.txt are fetched again.'''
    cache, log = tmp_path / 'cache', []
    first_docs = check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    first, pages = state.latest_dir(cache), snapshot_of(state.latest_docs(cache))
    got = check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert log == LOG_HEAD_ONLY
    assert state.latest_dir(cache) != first
    assert snapshot_of(state.latest_docs(cache)) == pages
    assert got == first_docs


def test_the_swap_keeps_the_generation_it_replaced(tmp_path, docs_dir):
    '''A reader that resolved latest just before a swap can still read the
    generation it resolved; older generations go once STAGING_GRACE old.'''
    cache = tmp_path / 'cache'
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    first = state.latest_dir(cache)
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    second = state.latest_dir(cache)
    for old in (first, second):
        os.utime(old, (0, 0))  # older than STAGING_GRACE
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    third = state.latest_dir(cache)
    assert not first.exists()
    assert second.is_dir() and third not in (first, second)
    assert generations(cache) == sorted([second.name, third.name])


def test_a_replaced_generation_survives_the_next_swap_within_the_grace(tmp_path):
    '''prune_generations ages a generation by its folder mtime, so one last
    written long ago would go in the very next swap, though a reader may have
    resolved it just before the swap that replaced it. A swap touches the
    generation it replaces, so that one keeps a full STAGING_GRACE.'''
    cache = tmp_path / 'cache'
    cache.mkdir()
    first, second, third = (cache / f'{state.GENERATION_PREFIX}{name}' for name in 'abc')
    for folder in (first, second, third):
        folder.mkdir()
    check.swap_latest(cache, first)
    os.utime(first, (time.time() - 2 * check.STAGING_GRACE,) * 2)
    check.swap_latest(cache, second)
    check.swap_latest(cache, third)
    assert generations(cache) == sorted([first.name, second.name, third.name])
    assert state.latest_dir(cache) == third


def test_a_migrated_legacy_folder_survives_the_next_swap_within_the_grace(tmp_path):
    '''As the swap touches a generation it replaces, so it touches the
    legacy latest/ folder it renames aside.'''
    cache = tmp_path / 'cache'
    legacy = cache / state.LATEST
    legacy.mkdir(parents=True)
    os.utime(legacy, (time.time() - 2 * check.STAGING_GRACE,) * 2)
    first, second = (cache / f'{state.GENERATION_PREFIX}{name}' for name in 'ab')
    for folder in (first, second):
        folder.mkdir()
    check.swap_latest(cache, first)
    (aside,) = [cache / name for name in generations(cache) if name != first.name and name != second.name]
    check.swap_latest(cache, second)
    assert aside.is_dir()


def test_a_swap_over_a_link_to_a_removed_generation_still_swaps(tmp_path):
    '''A latest link left dangling, say by hand, is repaired by the next swap
    rather than refused.'''
    cache = tmp_path / 'cache'
    cache.mkdir()
    first, second = (cache / f'{state.GENERATION_PREFIX}{name}' for name in 'ab')
    for folder in (first, second):
        folder.mkdir()
    check.swap_latest(cache, first)
    shutil.rmtree(first)
    check.swap_latest(cache, second)
    assert state.latest_dir(cache) == second


def test_the_swap_never_leaves_latest_missing(tmp_path, docs_dir, monkeypatch):
    '''D3: the swap makes the new link under a temp name and moves it onto
    latest by one os.replace, so when the new link is made, latest still
    names the previous generation, and a reader never finds no record.'''
    cache = tmp_path / 'cache'
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    before = state.latest_dir(cache)
    real, seen = pathlib.Path.symlink_to, []

    def spy(self, target, *args, **kwargs):
        seen.append((state.latest_dir(cache), (cache / state.LATEST).exists(), state.read_fetch(cache)))
        return real(self, target, *args, **kwargs)
    monkeypatch.setattr(pathlib.Path, 'symlink_to', spy)
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert seen == [(before, True, state.read_fetch_at(before))]
    assert state.latest_dir(cache) != before


def test_a_live_swap_prunes_on_the_wall_clock(tmp_path, docs_dir):
    '''The swap prunes against time.time(), the clock folder mtimes use: a
    fresh generation folder, which may be another check's staging folder,
    stays, and one 2 * STAGING_GRACE old goes unless the swap replaced it.'''
    cache = tmp_path / 'cache'
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    first = state.latest_dir(cache)
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    second = state.latest_dir(cache)
    stamp = time.time() - 2 * check.STAGING_GRACE
    for old in (first, second):
        os.utime(old, (stamp, stamp))
    other = cache / f'{state.GENERATION_PREFIX}other'
    write_tree(other, {'docs/tools.md': DOCS['tools.md']})
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert not first.exists()
    assert second.is_dir() and other.is_dir()
    assert generations(cache) == sorted([second.name, other.name, state.latest_dir(cache).name])


def test_pruning_spares_a_young_staging_folder(tmp_path, docs_dir):
    '''A generation folder younger than STAGING_GRACE may be another
    check's staging folder, so it stays; one at least STAGING_GRACE old goes,
    unless kept. Folders without the prefix, such as release snapshots, and
    the latest link itself always stay.'''
    cache, now = tmp_path / 'cache', NOW.timestamp()
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    current = state.latest_dir(cache)
    ages = {current: 10 * check.STAGING_GRACE, cache / 'latest.young': check.STAGING_GRACE - 1,
            cache / 'latest.edge': check.STAGING_GRACE, cache / 'latest.old': 10 * check.STAGING_GRACE,
            cache / '2.1.900': 10 * check.STAGING_GRACE}
    for folder, age in ages.items():
        write_tree(folder, {'docs/tools.md': DOCS['tools.md']})
        os.utime(folder, (now - age, now - age))
    check.prune_generations(cache, {current}, now)
    assert sorted(p.name for p in cache.iterdir()) == sorted(['2.1.900', state.LATEST, current.name, 'latest.young'])
    assert state.latest_dir(cache) == current


def test_a_legacy_latest_folder_is_migrated_to_a_generation(tmp_path, docs_dir):
    '''Caches written before plan 109 hold latest/ as a real folder. The
    first swap renames it aside as the generation it replaced.'''
    cache, log = tmp_path / 'cache', []
    prime_cache(cache, docs_dir, legacy=True)  # a real latest/ folder, as caches before plan 109 hold
    legacy = snapshot_of(cache / state.LATEST)
    check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert (cache / state.LATEST).is_symlink()
    # the head was unchanged, so the pages were seeded: the fetch log holds changelog and llms only
    assert log == LOG_HEAD_ONLY
    current = state.latest_dir(cache)
    (aside,) = [cache / name for name in generations(cache) if name != current.name]
    assert snapshot_of(aside) == legacy


def test_a_failed_changelog_or_llms_fetch_leaves_the_cache_as_it_was(tmp_path, docs_dir):
    '''A FetchError or SetupError from the changelog or llms.txt is raised
    before the run makes a generation, so the cache keeps only its own.'''
    cache = tmp_path / 'cache'
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    before, files = sorted(p.name for p in cache.iterdir()), snapshot_of(state.latest_dir(cache))
    changelog = MANIFEST.sources['changelog']
    bad = [({}, {changelog: 503}, check.FetchError), ({'llms.txt': '# Fixture docs\n'}, None, check.FetchError),
           ({'changelog.md': DOCS['changelog.md'].replace('label="2.1.902"', 'label="2.1.x"')}, None, state.SetupError)]
    for files_served, codes, error in bad:
        write_tree(docs_dir, {**DOCS, **files_served})
        with pytest.raises(error):
            check.live_docs(MANIFEST, cache, serving(docs_dir, codes=codes), NOW)
        assert sorted(p.name for p in cache.iterdir()) == before
        assert snapshot_of(state.latest_dir(cache)) == files


def test_a_page_that_fails_is_left_out_and_the_swap_goes_ahead(tmp_path, docs_dir):
    '''D4: a page whose fetch fails is left out of the new generation, and
    latest still swaps to it, so the next run at that head fetches that page
    alone. The generation it replaced keeps its own copy.'''
    cache, log = tmp_path / 'cache', []
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    before = state.latest_dir(cache)
    write_tree(docs_dir, {'changelog.md': HEAD_903})
    url = docs.page_url('tools', MANIFEST.sources)
    got = check.live_docs(MANIFEST, cache, serving(docs_dir, fail={url}), NOW)
    assert (got.errors, got.unread, got.pages['tools']) == ([f'{url}: timed out'], {'tools'}, None)
    assert state.latest_dir(cache) != before
    assert state.read_fetch(cache)['changelog_head'] == '2.1.903'
    assert not (state.latest_docs(cache) / 'tools.md').exists()
    assert (before / 'docs' / 'tools.md').is_file()
    check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert log == LOG_HEAD_ONLY + [url]


def test_an_unchanged_head_with_no_cached_docs_seeds_nothing(tmp_path, docs_dir):
    '''A generation whose docs/ is gone, such as one cleared by hand, seeds
    nothing: the run fetches every page it lacks.'''
    cache, log = tmp_path / 'cache', []
    first = check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    shutil.rmtree(state.latest_docs(cache))
    got = check.live_docs(MANIFEST, cache, serving(docs_dir, log), NOW)
    assert sorted(log) == sorted(LOG_HEAD_ONLY + [docs.page_url(p, MANIFEST.sources) for p in MANIFEST.pages()])
    assert got == first


def test_the_pages_come_from_the_generation_the_run_built(tmp_path, docs_dir, monkeypatch):
    '''Another check may swap latest on just after this run's swap, so the
    run reads its pages from the generation it built, not through the link,
    and keeps that generation.'''
    cache = tmp_path / 'cache'
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    first = state.latest_dir(cache)
    write_tree(docs_dir, {'changelog.md': HEAD_903,
                          'tools.md': DOCS['tools.md'].replace('runs alpha jobs', 'runs alpha batches')})
    swap, built = check.swap_latest, []

    def and_then_another(cache, generation):
        swap(cache, generation)
        built.append(generation)
        swap(cache, first)  # another check, finishing just after, swaps latest on
    monkeypatch.setattr(check, 'swap_latest', and_then_another)
    got = check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert 'runs alpha batches' in got.pages['tools']
    assert state.latest_dir(cache) == first and built[0].is_dir()


def test_a_migrated_legacy_folder_is_kept_however_old(tmp_path, docs_dir):
    '''The legacy folder the first swap renames aside is the generation it
    replaced, so it stays even when older than STAGING_GRACE.'''
    cache = tmp_path / 'cache'
    prime_cache(cache, docs_dir, legacy=True)
    legacy = snapshot_of(cache / state.LATEST)
    os.utime(cache / state.LATEST, (0, 0))
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    (aside,) = [cache / name for name in generations(cache) if name != state.latest_dir(cache).name]
    assert snapshot_of(aside) == legacy


def test_prime_cache_leaves_the_layout_a_live_check_leaves(tmp_path, docs_dir):
    '''Fixtures start from the cache a live check writes: a latest link to
    one generation. A second prime swaps the link to a new generation.'''
    primed, live = tmp_path / 'primed', tmp_path / 'live'
    prime_cache(primed, docs_dir)
    check.live_docs(MANIFEST, live, serving(docs_dir), NOW)
    for cache in (primed, live):
        assert (cache / state.LATEST).is_symlink()
        assert generations(cache) == [state.latest_dir(cache).name]
    assert snapshot_of(state.latest_docs(primed)) == snapshot_of(state.latest_docs(live))
    assert state.read_fetch(primed)['changelog_head'] == state.read_fetch(live)['changelog_head']
    first = state.latest_dir(primed)
    prime_cache(primed, docs_dir, head='2.1.288')
    assert state.latest_dir(primed) != first
    assert state.read_fetch(primed)['changelog_head'] == '2.1.288'


def test_a_corrupt_fetch_record_is_a_setup_error(tmp_path, docs_dir):
    cache = tmp_path / 'cache'
    record = state.fetch_record(cache)
    record.parent.mkdir(parents=True)
    record.write_text('[]')
    with pytest.raises(state.SetupError) as err:
        check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert str(err.value) == f'{record}: names no changelog_head release; delete it and run check'


def test_docs_read_as_other_than_utf8_are_a_setup_error_or_a_fetch_error(tmp_path, docs_dir):
    '''A local or cached file is a SetupError naming it; a fetched one is a
    fetch error, so a page is left unread and uncached, as on a failed fetch.'''
    (docs_dir / 'tools.md').write_bytes(b'\xff\xfe')
    with pytest.raises(state.SetupError) as err:
        offline(docs_dir)
    assert str(err.value) == f"{docs_dir / 'tools.md'}: not UTF-8 text (invalid start byte at byte 0)"
    cache = tmp_path / 'cache'
    got = check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert (got.errors, got.unread) == ([f"{docs.page_url('tools', MANIFEST.sources)}: not UTF-8 text"], {'tools'})
    assert not (state.latest_docs(cache) / 'tools.md').exists()
    (docs_dir / 'changelog.md').write_bytes(b'\xff\xfe')
    with pytest.raises(check.FetchError) as err:
        check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert str(err.value) == f"{MANIFEST.sources['changelog']}: not UTF-8 text"


def test_an_answer_other_than_200_or_404_is_an_http_error(tmp_path, docs_dir):
    '''A page so answered is left unread and uncached; the changelog so
    answered fails the fetch.'''
    cache, url = tmp_path / 'cache', docs.page_url('tools', MANIFEST.sources)
    got = check.live_docs(MANIFEST, cache, serving(docs_dir, codes={url: 500}), NOW)
    assert (got.errors, got.unread) == ([f'{url}: HTTP 500'], {'tools'})
    assert not (state.latest_docs(cache) / 'tools.md').exists()
    changelog = MANIFEST.sources['changelog']
    with pytest.raises(check.FetchError) as err:
        check.live_docs(MANIFEST, cache, serving(docs_dir, codes={changelog: 503}), NOW)
    assert str(err.value) == f'{changelog}: HTTP 503'


def test_an_llms_txt_listing_no_code_page_is_an_error_not_every_page_missing(tmp_path, docs_dir):
    '''A local copy is a setup error. A fetched one is a fetch error, which
    leaves the cache as it was.'''
    write_tree(docs_dir, {'llms.txt': '# Fixture docs\n'})
    with pytest.raises(state.SetupError) as err:
        offline(docs_dir)
    assert str(err.value) == f"{docs_dir / 'llms.txt'}: lists no code pages"
    cache = tmp_path / 'cache'
    with pytest.raises(check.FetchError) as err:
        check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert str(err.value) == f"{MANIFEST.sources['llms']}: lists no code pages"
    assert not state.fetch_record(cache).exists()


def test_a_404_removes_the_stale_copy_and_reads_as_a_missing_page(tmp_path, docs_dir):
    cache = tmp_path / 'cache'
    s = fixture_state(docs_dir)
    check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    (docs_dir / 'platform_pricing.md').unlink()
    write_tree(docs_dir, {'changelog.md': DOCS['changelog.md'].replace(
        '<Update label="2.1.902"', '<Update label="2.1.903" description="October 3, 2026">\n</Update>\n'
        '<Update label="2.1.902"')})
    got = check.live_docs(MANIFEST, cache, serving(docs_dir), NOW)
    assert not (state.latest_docs(cache) / 'platform_pricing.md').exists()
    found, _ = check.compare(MANIFEST, s, TERMS, got)
    assert [(f.kind, f.page) for f in found] == [('missing-page', 'platform:pricing')]


def run_check(repo, cache, folder=None, today=date(2026, 9, 5), fetch=None):
    return check.check(state.Source(repo), cache, docs_dir=folder, today=today, now=NOW, fetch=fetch)


@pytest.mark.parametrize('today, code', [(date(2026, 9, 8), 0), (date(2026, 9, 9), 1)])
def test_exit_zero_before_the_cap_and_one_once_a_move_is_due(tmp_path, docs_dir, today, code):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    got, report, _ = run_check(repo, tmp_path / 'cache', docs_dir, today)
    assert (got, report['due']['move']['due']) == (code, bool(code))


# The fixture changelog as the page has served it since 2026-10-20: bold
# labels, no dates.
BOLD_CHANGELOG = '\n'.join([
    '# Fixture changelog', '',
    '**2.1.902**', '', '**Changed**', '', '* Changed how `BETA_ENV` is read', '',
    '**1 bug fix**', '', '* Fixed a crash in the fixture tool', '',
    '**2.1.901**', '', '* Added `ALPHA_ENV` to the alpha tools', '',
    '**2.1.900**', '', '* First fixture release', ''])


@pytest.mark.parametrize('today', [date(2026, 9, 8), date(2026, 9, 9)])
def test_a_bold_label_changelog_checks_as_the_tagged_one_does(tmp_path, docs_dir, today):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    tagged = run_check(repo, tmp_path / 'cache', docs_dir, today)
    write_tree(docs_dir, {'changelog.md': BOLD_CHANGELOG})
    bold = run_check(repo, tmp_path / 'cache', docs_dir, today)
    assert bold[0] == tagged[0]
    assert {k: bold[1][k] for k in ('latest_release', 'untriaged', 'releases', 'due', 'errors')} == {
        k: tagged[1][k] for k in ('latest_release', 'untriaged', 'releases', 'due', 'errors')}


def test_the_changelog_line_counts_the_releases_after_the_cursor_and_never_sets_the_exit(tmp_path, docs_dir):
    s = fixture_state(docs_dir)
    s['triaged'] = {'release': '2.1.901', 'date': '2026-09-01'}
    repo = fixture_repo(tmp_path / 'repo', {GUIDE_PATH: guide_text(), state.MANIFEST: MANIFEST_TOML,
                                            state.CONFORMANCE: FIXTURE_CONFORMANCE,
                                            state.BASELINE: state.dump_baseline(s)})
    code, report, path = run_check(repo, tmp_path / 'cache', docs_dir, date(2026, 9, 8))
    assert report['untriaged'] == ['2.1.902']
    assert list(report['releases']) == ['2.1.902']
    assert report['due']['changelog']['due'] is True
    assert code == 0
    assert ('changelog: 1 release(s) untriaged, oldest 2.1.902; last triage 2026-09-01; batch due from 2026-09-08, '
            'due') in check.summary(report, path)


def test_the_move_line_names_the_cap_date(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    code, report, path = run_check(repo, tmp_path / 'cache', docs_dir, date(2026, 9, 9))
    assert (code, report['due']['move']) == (1, {'reference': '2.1.900', 'ahead': 2, 'due_from': '2026-09-09',
                                                  'due': True})
    lines = check.summary(report, path)
    assert 'move: 2 release(s) past the reference release 2.1.900; cap due from 2026-09-09, due' in lines
    assert 'audit: next at the move: alpha' in lines
    early = check.summary(run_check(repo, tmp_path / 'cache', docs_dir)[1], path)
    assert 'move: 2 release(s) past the reference release 2.1.900; cap due from 2026-09-09' in early


@pytest.mark.parametrize('today, code', [(date(2026, 9, 11), 0), (date(2026, 9, 12), 1)])
def test_the_cap_is_the_manifests_move_days_not_the_changelog_days(tmp_path, docs_dir, today, code):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {state.MANIFEST: MANIFEST_TOML.replace('move_days = 7', 'move_days = 10')})
    got, report, _ = run_check(repo, tmp_path / 'cache', docs_dir, today)
    assert (got, report['due']['move']['due_from']) == (code, '2026-09-12')


def test_changed_blocks_alone_exit_zero_and_wait_for_the_move(tmp_path, docs_dir):
    '''Stale citations alone exit 0 too: the citer test below pins that.'''
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(docs_dir, {'events.md': DOCS['events.md'].replace('fires on beta', 'fires on gamma')})
    code, report, path = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['due']['move']['due'], report['at_move']['blocks']) == (0, False, 1)
    assert 'blocks: 0 changed' not in '\n'.join(check.summary(report, path))


GUARD_MANIFEST = MANIFEST_TOML + "\n[[probe]]\nid = 'p1'\nsections = ['beta.reference']\nguard = true\n" \
                                 "\n[[probe]]\nid = 'p2'\nsections = ['beta.reference']\n"


def probe_log(*specs):
    head = '| Date | Version | Binary | Probe | Outcome | Finding | Flags |\n|---|---|---|---|---|---|---|\n'
    return head + ''.join(f'| {d} | {v} | ~/c | {p} | {o} | x | |\n' for d, v, p, o in specs)


def test_a_committed_guard_diverges_exits_one(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {state.MANIFEST: GUARD_MANIFEST,
                      state.PROBES: probe_log(('2026-10-01', '2.1.902', 'p1', 'DIVERGES'))})
    code, report, path = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['due']['unsettled_guards']) == (1, [{'probe': 'p1', 'why': 'DIVERGES with no later PASS'}])
    assert report['at_move']['probes'] == []  # a guard never waits for the move
    assert 'unsettled guard probes: p1 (DIVERGES with no later PASS)' in check.summary(report, path)


def test_a_guard_that_passed_after_diverging_exits_zero(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {state.MANIFEST: GUARD_MANIFEST,
                      state.PROBES: probe_log(('2026-10-01', '2.1.902', 'p1', 'DIVERGES'),
                                              ('2026-10-02', '2.1.902', 'p1', 'PASS'))})
    code, report, _ = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['due']['unsettled_guards']) == (0, [])


def test_a_non_guard_diverges_waits_for_the_move(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {state.MANIFEST: GUARD_MANIFEST,
                      state.PROBES: probe_log(('2026-10-01', '2.1.902', 'p2', 'DIVERGES'),
                                              ('2026-10-01', '2.1.902', 'p1', 'PASS'))})
    code, report, path = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['due']['unsettled_guards'], report['at_move']['probes']) == (
        0, [], [{'probe': 'p2', 'why': 'DIVERGES with no later PASS'}])
    assert 'probes at the move: p2 (DIVERGES with no later PASS)' in check.summary(report, path)


def test_a_lint_failure_is_due_at_once(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(docs_dir, {'events.md': DOCS['events.md'].replace('fires on beta', 'fires on gamma')})
    assert run_check(repo, tmp_path / 'cache', docs_dir)[0] == 0  # a changed block waits for the move
    write_tree(docs_dir, DOCS)
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    code, report, _ = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['due']['lint']) == (1, 1)


def test_a_reference_only_section_without_its_label_is_a_lint_failure_due_at_once(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {state.CONFORMANCE: FIXTURE_CONFORMANCE.replace("'beta.overview', ", '')})
    code, report, _ = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['due']['lint'], report['lint']['violations']) == (1, 1, [
        'section beta.overview: its reference-only label does not match baseline.json; run `'
        'uv run python build/cc_guide/cli.py baseline stamp`'])


def test_a_label_newer_than_the_changelog_just_read_is_a_note_that_is_not_due(tmp_path, docs_dir):
    '''R6.2: check lints with the changelog it read. A guide label above that
    changelog's newest release cannot be judged, so the report carries a note
    and the lint term stays 0.'''
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('First verified at 2.1.900.', 'First verified at 2.1.950.'))
    code, report, _ = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['due']['lint'], report['lint']) == (0, 0, {
        'violations': [],
        'notes': ["guide line 9: 2.1.950 is newer than the changelog's newest release 2.1.902; not checked"]})


def test_check_names_a_missing_block_from_the_cached_snapshot(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    cache = tmp_path / 'cache'
    write_tree(state.snapshot_docs(cache, '2.1.900'), {'events.md': DOCS['events.md']})
    write_tree(docs_dir, {'events.md': DOCS['events.md'].replace('## Payload', '## Body')})
    _, report, _ = run_check(repo, cache, docs_dir)
    assert [(f['kind'], f['key']) for f in report['findings']['beta']] == [
        ('missing', 'Events › Payload'), ('new', 'Events › Body')]


def test_a_network_failure_exits_two_and_is_reported(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    code, report, path = run_check(repo, tmp_path / 'cache',
                                   fetch=serving(docs_dir, fail={MANIFEST.sources['changelog']}))
    assert code == 2
    assert report['errors'] == [f"{MANIFEST.sources['changelog']}: timed out"]
    assert json.loads(path.read_text())['exit'] == 2


def test_a_failed_fetch_still_names_the_next_audit(tmp_path, docs_dir):
    '''R6.3: the due rules always run. The next audit needs only the
    baseline, so a failed changelog fetch still reports it beside its exit 2,
    and the summary prints it. The move needs the changelog, so it is absent.'''
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    code, report, path = run_check(repo, tmp_path / 'cache', today=date(2026, 10, 4),
                                   fetch=serving(docs_dir, fail={MANIFEST.sources['changelog']}))
    assert (code, report['at_move']['audit']) == (2, 'alpha')
    assert set(report['due']) == {'lint', 'unsettled_guards', 'guards'}
    assert 'audit: next at the move: alpha' in check.summary(report, path)


def test_a_failed_page_fetch_exits_two_without_comparing_that_page(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    url = docs.page_url('tools', MANIFEST.sources)
    code, report, _ = run_check(repo, tmp_path / 'cache', fetch=serving(docs_dir, fail={url}))
    assert (code, report['errors'], report['findings']['alpha']) == (2, [f'{url}: timed out'], [])


def test_a_malformed_changelog_is_a_setup_error(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(docs_dir, {'changelog.md': DOCS['changelog.md'].replace('label="2.1.902"', 'label="2.1.x"')})
    with pytest.raises(state.SetupError) as err:
        run_check(repo, tmp_path / 'cache', docs_dir)
    assert str(err.value) == "changelog: line 8: not a release label: '2.1.x'"


def test_the_report_is_keyed_by_the_baseline_hash_and_check_writes_only_its_cache_files(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    cache = tmp_path / 'cache'

    def written():  # rglob does not follow the latest link, so it lists the link and its generation
        return sorted(p.relative_to(cache).as_posix() for p in cache.rglob('*') if p.is_file() or p.is_symlink())
    _, report, path = run_check(repo, cache, docs_dir)
    baseline_sha = report['hashes']['baseline']
    assert path == cache / 'reports' / f'{baseline_sha[:12]}.json'
    assert set(report) == {'generated_at', 'inputs', 'docs', 'hashes', 'lint', 'stale', 'latest_release', 'findings',
                           'deselected', 'citing', 'llms', 'untriaged', 'releases', 'due', 'at_move', 'advances',
                           'errors', 'exit'}
    assert git(repo, 'status', '--porcelain') == ''
    assert written() == [f'reports/{baseline_sha[:12]}.json']
    run_check(repo, cache, fetch=serving(docs_dir))
    assert git(repo, 'status', '--porcelain') == ''
    gen = os.readlink(cache / state.LATEST)
    assert written() == [state.LATEST, f'{gen}/docs/changelog.md', f'{gen}/docs/env-vars.md', f'{gen}/docs/events.md',
                         f'{gen}/docs/llms.txt', f'{gen}/docs/platform_pricing.md', f'{gen}/docs/tools.md',
                         f'{gen}/fetch.json', f'reports/{baseline_sha[:12]}.json']


def test_llms_slugs_added_and_removed_since_the_baseline_are_listed(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(docs_dir, {'llms.txt': DOCS['llms.txt'].replace('plugins/components', 'plugins/parts')})
    _, report, _ = run_check(repo, tmp_path / 'cache', docs_dir)
    assert report['llms'] == {'added': ['plugins/parts'], 'removed': ['plugins/components']}


def test_the_summary_prints_a_block_keyed_by_a_bare_heading_as_a_block(tmp_path, docs_dir):
    '''A bare `#` heading keys its block with the empty string, which still
    names a block of the page, not the page.'''
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(docs_dir, {'events.md': DOCS['events.md'] + '#\n\nA bare heading.\n'})
    _, report, path = run_check(repo, tmp_path / 'cache', docs_dir)
    assert '  [beta] new events ›  (candidates: beta.overview, beta.reference)' in check.summary(report, path)


def citing_repo(root, folder):
    '''The drift repo plus three committed citers: one stale against
    alpha.overview (changed 2.1.900), two current.'''
    repo = drift_repo(root, folder)
    write_tree(repo, {'hooks/old.sh': '#!/bin/sh\n# cc-guide: alpha.overview @2.1.899\nexit 0\n',
                      'agents/beta.md': '---\nname: beta\n# cc-guide: beta.overview beta.reference @2.1.900\n---\n',
                      'CLAUDE.md': '<!-- cc-guide: beta.reference @2.1.900 -->\n# Notes\n'})
    git(repo, 'add', '-A')
    git(repo, 'commit', '-qm', 'cite the guide')
    return repo


def test_the_report_lists_each_candidate_sections_citers_and_the_stale_backlog(tmp_path, docs_dir):
    '''R6.8: the citing files of every candidate section, from the index at
    the same inputs, and the stale backlog by section. Stale citations are
    never due (R6.7).'''
    repo = citing_repo(tmp_path / 'repo', docs_dir)
    code, report, _ = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['stale'], report['citing']) == (0, {'alpha.overview': ['hooks/old.sh']}, {})
    write_tree(docs_dir, {'events.md': DOCS['events.md'].replace('fires on beta', 'fires on gamma')})
    code, report, path = run_check(repo, tmp_path / 'cache', docs_dir)
    assert [(f['kind'], f['candidates']) for f in report['findings']['beta']] == [('changed', ['beta.reference'])]
    assert (code, report['citing']) == (0, {'beta.reference': ['CLAUDE.md', 'agents/beta.md']})
    lines = check.summary(report, path)
    assert lines[2:4] == ['stale citations: 1 file(s) under 1 section(s), informational',
                          '  alpha.overview: hooks/old.sh']
    at = lines.index('files citing a candidate section:')
    assert lines[at + 1] == '  beta.reference: CLAUDE.md, agents/beta.md'


def test_check_reads_citations_at_its_inputs_and_lints_them(tmp_path, docs_dir):
    '''R6.1-R6.2: the citation index comes from the same ref as the rest, and
    a misplaced citation is a lint failure, due at once.'''
    repo = citing_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {'hooks/old.sh': '#!/bin/sh\nexit 0\n# cc-guide: alpha.overview @2.1.899\n'})
    code, report, _ = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (code, report['lint']['violations']) == (
        1, ['hooks/old.sh:3: a citation goes on a line before the first line of code (R4.1)'])
    code, report, _ = check.check(state.Source(repo, 'main'), tmp_path / 'cache', docs_dir=docs_dir,
                                  today=date(2026, 9, 5), now=NOW, fetch=None)
    assert (code, report['lint']['violations'], report['stale']) == (0, [], {'alpha.overview': ['hooks/old.sh']})


def candidate(version, path='/bin/claude', where='PATH'):
    return probes.Candidate(pathlib.Path(path), pathlib.Path(path), version, where)


GUARDS_PARSED = MANIFEST._replace(probes={'g1': (['beta.reference'], []), 'g2': (['beta.reference'], [])},
                                    guards=('g1', 'g2'))


def test_a_version_with_a_guard_pass_row_is_not_due():
    rows = [state.ProbeRow(date(2026, 10, 1), '2.1.345', 'g1', 'PASS'),
            state.ProbeRow(date(2026, 10, 1), '2.1.345', 'g2', 'PASS')]
    assert check.due_guards(GUARDS_PARSED, rows, [candidate('2.1.345')]) == []
    assert check.due_guards(GUARDS_PARSED, rows, [candidate('2.1.346', '/new/claude')]) == [
        {'version': '2.1.346', 'path': '/new/claude', 'probes': ['g1', 'g2']}]


def test_a_diverges_row_keeps_the_guards_due_on_that_version():
    rows = [state.ProbeRow(date(2026, 10, 1), '2.1.345', 'g1', 'PASS'),
            state.ProbeRow(date(2026, 10, 1), '2.1.345', 'g2', 'DIVERGES')]
    assert check.due_guards(GUARDS_PARSED, rows, [candidate('2.1.345')]) == [
        {'version': '2.1.345', 'path': '/bin/claude', 'probes': ['g2']}]


def test_two_binaries_at_one_version_give_one_entry():
    found = [candidate('2.1.345', '/a/claude'), candidate('2.1.345', '/b/claude', 'Desktop')]
    assert check.due_guards(GUARDS_PARSED, [], found) == [
        {'version': '2.1.345', 'path': '/a/claude', 'probes': ['g1', 'g2']}]


def test_two_binaries_at_two_versions_give_two_entries():
    found = [candidate('2.1.344', '/a/claude'), candidate('2.1.345', '/b/claude')]
    assert [e['version'] for e in check.due_guards(GUARDS_PARSED, [], found)] == ['2.1.344', '2.1.345']


def test_a_candidate_with_no_version_is_skipped():
    assert check.due_guards(GUARDS_PARSED, [], [candidate(None)]) == []


def test_no_binary_found_means_no_guard_due(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    code, report, path = check.check(state.Source(repo), tmp_path / 'cache', docs_dir=docs_dir,
                                     today=date(2026, 9, 5), now=NOW, fetch=None, binaries=lambda: [])
    assert (code, report['due']['guards'], report['errors']) == (0, [], [])
    assert 'guards: none due' in check.summary(report, path)


def test_a_guard_due_on_a_new_binary_is_reported_and_never_changes_the_exit(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {state.MANIFEST: GUARD_MANIFEST})
    seen = check.check(state.Source(repo), tmp_path / 'cache', docs_dir=docs_dir, today=date(2026, 9, 5),
                       now=NOW, fetch=None, binaries=lambda: [candidate('2.1.345', '/new/claude')])
    code, report, path = seen
    assert (code, report['due']['guards']) == (0, [{'version': '2.1.345', 'path': '/new/claude', 'probes': ['p1']}])
    assert 'guards: p1 due on 2.1.345 at /new/claude' in check.summary(report, path)


TWO_GUARDS_MANIFEST = MANIFEST_TOML + "\n[[probe]]\nid = 'p1'\nsections = ['beta.reference']\nguard = true\n" \
                                      "\n[[probe]]\nid = 'p3'\nsections = ['beta.reference']\nguard = true\n"


def test_the_summary_names_each_due_probe_and_each_binary(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    write_tree(repo, {state.MANIFEST: TWO_GUARDS_MANIFEST})
    found = [candidate('2.1.344', '/a/claude'), candidate('2.1.345', '/b/claude')]
    _, report, path = check.check(state.Source(repo), tmp_path / 'cache', docs_dir=docs_dir, today=date(2026, 9, 5),
                                  now=NOW, fetch=None, binaries=lambda: found)
    assert ('guards: p1, p3 due on 2.1.344 at /a/claude; p1, p3 due on 2.1.345 at /b/claude'
            in check.summary(report, path))


def test_the_report_and_summary_list_each_advances_line_waiting(tmp_path, docs_dir):
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    code, report, path = run_check(repo, tmp_path / 'cache', docs_dir)
    assert report['advances'] == []
    assert 'advances: 0 waiting' in check.summary(report, path)
    s = state.parse_baseline((repo / state.BASELINE).read_text())
    s['advances'] = [{'release': '2.1.902', 'item': '2.1.902#2', 'artifact': 'hooks/gate.sh', 'line': 'drop it'},
                     {'release': '2.1.901', 'item': '2.1.901#1', 'artifact': 'agents/beta.md', 'line': 'use ALPHA_ENV'}]
    write_tree(repo, {state.BASELINE: state.dump_baseline(s)})
    again, report, path = run_check(repo, tmp_path / 'cache', docs_dir)
    assert (again, report['advances']) == (code, s['advances'])
    lines = check.summary(report, path)
    at = lines.index('advances: 2 waiting')
    assert lines[at + 1:at + 3] == ['  2.1.902#2 -> hooks/gate.sh: drop it', '  2.1.901#1 -> agents/beta.md: use ALPHA_ENV']
    assert lines[at + 3].startswith('audit: ')
