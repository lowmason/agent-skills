'''Tests for cli.py: exit codes, which inputs each subcommand reads, each
`baseline` subcommand's write set, and the manual bookkeeping that brings
check to exit 0 (drift spec R5, R6.1, R7; Validation 1).'''
import io
import json
import os
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

import baseline
import check
import cli
import cli_versions
import notice
import probes
import state
import test_check
from cc_fixtures import (DOCS, DROPPED_MANIFEST, EXTRA_MANIFEST, FIXTURE_CONFORMANCE, GUIDE_IDS, GUIDE_PATH, MANIFEST_TOML,  # noqa: F401
                         MARKDOWN_PAGE, MDX_PAGE, NO_BETA_GUIDE, NO_BETA_MANIFEST, docs_dir, drift_repo,
                         fixture_repo, git, guide_text, isolated_home, prime_cache, with_extra,
                         without_beta_reference, write_tree)
from guide import HASH_FORM, STAMP_CLOSE, STAMP_OPEN, text_hash, sections as guide_sections


@pytest.fixture
def world(tmp_path, docs_dir, monkeypatch):
    '''A committed fixture repo, a primed cache, and cli pointed at both.'''
    repo = drift_repo(tmp_path / 'repo', docs_dir)
    cache = tmp_path / 'cache'
    prime_cache(cache, docs_dir)
    monkeypatch.setattr(cli, 'REPO', repo)
    return repo, cache, docs_dir


def main(cache, *argv, today=date(2026, 9, 5)):
    return cli.main(['--cache', str(cache), *argv], today=today)


def load(repo):
    return json.loads((repo / state.BASELINE).read_text())


def dirty(repo):
    return sorted(line[3:] for line in git(repo, 'status', '--porcelain').splitlines())


def test_lint_exits_zero_clean_one_on_a_violation_and_two_on_a_setup_error(world, capsys):
    repo, cache, _ = world
    assert main(cache, 'lint') == 0
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    assert main(cache, 'lint') == 1
    assert capsys.readouterr() == (
        'section alpha.overview: text differs from its text_hash; record it with'
        ' `uv run python build/cc_guide/cli.py baseline accept alpha.overview --substantive`'
        ' (flags its citers) or'
        ' `uv run python build/cc_guide/cli.py baseline accept alpha.overview --editorial`\n', '')
    assert main(cache, 'lint', '--ref', 'main') == 0
    (repo / state.BASELINE).unlink()
    assert main(cache, 'lint') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {state.BASELINE}: not found in the working tree\n')


@pytest.mark.parametrize('edit, manifest_text, line', [
    (with_extra, EXTRA_MANIFEST, 'section alpha.extra: missing from baseline.json; add it with '
                                 '`uv run python build/cc_guide/cli.py baseline add alpha.extra`'),
    (without_beta_reference, DROPPED_MANIFEST, 'section beta.reference: missing from the guide and manifest.toml;'
                                               ' drop it with `uv run python build/cc_guide/cli.py baseline drop'
                                               ' beta.reference`'),
], ids=['add', 'drop'])
def test_running_the_command_lint_prints_clears_the_id_set_violation(world, capsys, edit, manifest_text, line):
    '''Review Focus 5.'''
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(edit(guide.read_text()))
    (repo / state.MANIFEST).write_text(manifest_text)
    assert main(cache, 'lint') == 1
    assert capsys.readouterr().out == line + '\n'
    prefix = 'uv run python build/cc_guide/cli.py '
    command = line.split('`')[1]
    assert command.startswith(prefix)
    assert main(cache, *command[len(prefix):].split()) == 0
    assert main(cache, 'lint') == 0


@pytest.mark.usefixtures('world')  # the committed repo, with cli pointed at it
def test_a_label_newer_than_the_cached_changelog_is_a_note_not_a_violation(tmp_path, capsys):
    '''With only the bootstrap snapshot cached, a changelog that ends before the
    guide's labels, lint called each of them "not a changelog release label" and
    exited 1, so every local commit was refused. Such a label cannot be judged:
    it is a note on stderr and the exit stays 0 (owner, plan 43 final review,
    2026-10-12).'''
    snapshot_only = tmp_path / 'snapshot-only-cache'
    write_tree(state.snapshot_docs(snapshot_only, '2.1.288'), {
        'changelog.md': '<Update label="2.1.899" description="August 1, 2026">\n  * A bullet\n</Update>\n'})
    assert main(snapshot_only, 'lint') == 0
    note = "note: guide line {}: 2.1.900 is newer than the changelog's newest release 2.1.899; not checked\n"
    assert capsys.readouterr() == ('', note.format(6) * 2 + note.format(9))  # line 6 names 2.1.900 twice


def test_an_unlisted_label_below_the_cached_changelogs_newest_release_is_still_a_violation(world, capsys):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('First verified at 2.1.900.', 'First verified at 2.1.899.'))
    assert main(cache, 'lint') == 1
    assert capsys.readouterr() == ('guide line 9: 2.1.899 is not a changelog release label\n', '')


def test_help_shows_the_module_docstring_and_the_rebaseline_refusal(capsys):
    outs = []
    for argv in (['--help'], ['baseline', 'rebaseline', '--help']):
        with pytest.raises(SystemExit) as stop:
            cli.main(argv)
        assert stop.value.code == 0
        outs.append(capsys.readouterr().out)
    for out in (' '.join(o.split()) for o in outs):
        assert 'unlisted baselined block' in out
        assert 'also changed or gone' in out
        assert 'the whole page' in out
        assert 'it refuses when the latest fetch is at another release' in out
    assert '  lint [--ref REF]\n' in outs[0]  # the docstring's line breaks survive
    assert 'Offline gate over the guide, manifest.toml, baseline.json and every' in outs[0]
    assert '  baseline add ID [ID ...]\n' in outs[0]
    assert '  baseline drop ID [ID ...]\n' in outs[0]
    assert 'advance, audited and drop can move the oldest' in ' '.join(outs[0].split())
    assert '  baseline cite FILE [FILE ...]\n' in outs[0]
    assert '  baseline rehash\n' in outs[0]
    assert ('A three-part guide release label newer than the cached changelog'
            in ' '.join(outs[0].split()))  # the label note is for a release only


def test_help_says_what_drop_removes_and_that_stamp_follows_it(capsys):
    with pytest.raises(SystemExit) as stop:
        cli.main(['--help'])
    assert stop.value.code == 0
    out = ' '.join(capsys.readouterr().out.split())
    assert ('drop removes each named entry, and the ID from cited, once the guide and manifest.toml no longer have it.'
            ' It edits no citing file, and stamp follows it.') in out
    assert 'init --force is not the way to add or drop a section' in out
    assert 'advance, audited and drop can move the oldest `checked` or `audited`, which the stamp names, so stamp follows them.' in out


def test_check_reads_main_unless_told_otherwise(tmp_path, docs_dir, monkeypatch, capsys):
    repo = fixture_repo(tmp_path / 'repo', {GUIDE_PATH: guide_text()})
    write_tree(repo, {state.MANIFEST: MANIFEST_TOML, state.CONFORMANCE: FIXTURE_CONFORMANCE,
                      state.BASELINE: state.dump_baseline(baseline.init(
                          state.parse_manifest(MANIFEST_TOML), guide_text(), docs_dir, '2.1.900', '2026-09-02',
                          {i: '2.1.900' for i in GUIDE_IDS}))})
    monkeypatch.setattr(cli, 'REPO', repo)
    cache = tmp_path / 'cache'
    assert main(cache, 'check', '--docs', str(docs_dir)) == 2
    assert capsys.readouterr() == ('', f'cc-guide: {state.MANIFEST}: not found in main\n')
    assert main(cache, 'check', '--worktree', '--docs', str(docs_dir)) == 0


HOOK_NOW = datetime(2026, 9, 27, 9, 0, tzinfo=timezone.utc)


def hook(cache, *argv, today=date(2026, 9, 27)):
    '''check --hook as notice.sh refresh runs it, at HOOK_NOW.'''
    return cli.main(['--cache', str(cache), 'check', '--hook', *argv], today=today, now=HOOK_NOW)


def shown(cache):
    return json.loads((cache / notice.NOTICE).read_text())['systemMessage']


def test_check_hook_prints_nothing_and_leaves_the_notice_and_the_record(world, capsys):
    repo, cache, docs = world
    assert hook(cache, '--run', 'r1', '--docs', str(docs)) == 1
    assert capsys.readouterr() == ('', '')
    assert shown(cache) == 'cc-guide · 2 releases untriaged (last triage 25 d ago) → /cc-guide'
    record = notice.read_last_check(cache)
    assert (record['run'], record['exit'], record['ok_epoch']) == ('r1', 1, int(HOOK_NOW.timestamp()))
    assert hook(cache, '--run', 'r2', '--docs', str(docs), today=date(2026, 9, 5)) == 0
    assert capsys.readouterr() == ('', '')
    assert (cache / notice.NOTICE).read_text() == ''
    assert git(repo, 'status', '--porcelain') == ''


def test_check_hook_turns_a_failed_fetch_into_the_error_notice(world, capsys):
    '''A FetchError is an exit 2 report, not a raised error: after_check, not
    hook_failure, writes the notice and carries the last good check over.'''
    _, cache, _ = world
    url = test_check.MANIFEST.sources['changelog']
    earlier = HOOK_NOW - timedelta(days=3)
    notice.record_check(cache, 0, earlier, 'r0')

    def fetch(requested):
        raise check.FetchError(f'{requested}: timed out')
    assert cli.main(['--cache', str(cache), 'check', '--hook', '--run', 'r1'],
                    today=date(2026, 9, 27), now=HOOK_NOW, fetch=fetch) == 2
    assert capsys.readouterr() == ('', '')
    assert shown(cache).startswith('cc-guide · check failed: ')
    assert url in shown(cache)
    record = notice.read_last_check(cache)
    assert (record['run'], record['exit'], record['ok_epoch']) == ('r1', 2, int(earlier.timestamp()))


def test_check_hook_with_no_cache_writes_nothing_and_prints_nothing(isolated_home, monkeypatch, capsys):
    def no_cache():
        raise RuntimeError('no home')
    monkeypatch.setattr(cli, 'default_cache', no_cache)
    assert cli.main(['check', '--hook', '--run', 'r1']) == 2
    assert capsys.readouterr() == ('', '')
    assert not any(isolated_home.rglob('*'))


@pytest.mark.parametrize('failure', [
    pytest.param(state.SetupError('no manifest'), id='setup-error'),
    pytest.param(RuntimeError('boom'), id='crash'),
])
def test_check_hook_failure_that_cannot_write_is_silent(world, monkeypatch, capsys, failure):
    _, cache, docs = world

    def fail(*args, **kwargs):
        raise failure

    def unwritable(*args, **kwargs):
        raise OSError('read-only cache')
    monkeypatch.setattr(cli, 'check', fail)
    monkeypatch.setattr(notice, 'after_failure', unwritable)
    assert hook(cache, '--run', 'r1', '--docs', str(docs)) == 2
    assert capsys.readouterr() == ('', '')


def test_check_reports_each_stamped_guide_and_the_hook_names_one_behind_its_cli(world, capsys):
    '''The guide versions are informational in the report and never change the
    exit; the notice names a guide behind its CLI even when nothing else is due.'''
    repo, cache, docs = world
    write_tree(repo, {cli_versions.GUIDES[1][1]: '<!-- cli-stamp: agy 1.5.7 -->\n> Checked with agy 1.5.7.\n'})
    git(repo, 'add', '-A')
    git(repo, 'commit', '-qm', 'stamp the agy guide')
    installed = {'agy': '1.6.0\n'}.get  # codex has no stamp here, so it never runs
    assert cli.main(['--cache', str(cache), 'check', '--docs', str(docs)], today=date(2026, 9, 27),
                    now=HOOK_NOW, version_text=installed) == 1
    out = capsys.readouterr().out.splitlines()
    assert out[-3:-1] == [
        f'codex guide: skipped: no cli-stamp line for codex in {cli_versions.GUIDES[0][1]}',
        'agy guide: stamped 1.5.7, installed 1.6.0, behind']
    assert out[-1].startswith('something is due; report ')
    assert cli.main(['--cache', str(cache), 'check', '--hook', '--run', 'r1', '--docs', str(docs)],
                    today=date(2026, 9, 27), now=HOOK_NOW, version_text=installed) == 1
    assert shown(cache) == ('cc-guide · 2 releases untriaged (last triage 25 d ago) → /cc-guide'
                            ' · agy guide 1.5.7, installed 1.6.0')
    assert cli.main(['--cache', str(cache), 'check', '--hook', '--run', 'r2', '--docs', str(docs)],
                    today=date(2026, 9, 5), now=HOOK_NOW, version_text=installed) == 0
    assert shown(cache) == 'cc-guide · agy guide 1.5.7, installed 1.6.0'
    assert capsys.readouterr() == ('', '')


def test_check_hook_turns_a_setup_error_into_the_error_line(tmp_path, docs_dir, monkeypatch, capsys):
    '''A setup error raised before check() returns still leaves the notice
    and the record, so the hook never shows a stale report's outcome
    (deferred item "check's report and inputs", part a).'''
    repo = fixture_repo(tmp_path / 'repo', {GUIDE_PATH: guide_text()})
    monkeypatch.setattr(cli, 'REPO', repo)
    cache = tmp_path / 'cache'
    earlier = HOOK_NOW - timedelta(days=3)
    notice.record_check(cache, 0, earlier, 'r0')
    assert hook(cache, '--run', 'r1', '--docs', str(docs_dir)) == 2
    assert capsys.readouterr() == ('', '')
    assert shown(cache) == (f'cc-guide · check failed: {state.MANIFEST}: not found in main · '
                            'last good check 3 d ago → uv run python build/cc_guide/cli.py check')
    record = notice.read_last_check(cache)
    assert (record['run'], record['exit'], record['ok_epoch']) == ('r1', 2, int(earlier.timestamp()))


def test_check_hook_turns_a_crash_into_the_error_line(world, monkeypatch, capsys):
    _, cache, docs = world

    def boom(*args, **kwargs):
        raise RuntimeError('boom')
    monkeypatch.setattr(cli, 'check', boom)
    assert hook(cache, '--run', 'r1', '--docs', str(docs)) == 2
    assert capsys.readouterr() == ('', '')
    assert shown(cache) == ('cc-guide · check failed: RuntimeError: boom · no good check yet'
                            ' → uv run python build/cc_guide/cli.py check')
    assert notice.read_last_check(cache)['run'] == 'r1'


def test_run_goes_with_hook(world, capsys):
    _, cache, docs = world
    assert main(cache, 'check', '--run', 'r1', '--docs', str(docs)) == 2
    assert capsys.readouterr() == ('', 'cc-guide: --run goes with --hook\n')


def test_check_hook_writes_only_its_cache_files(world):
    '''R6.10: the report, the notice, its digest and the record, all in the
    cache, and nothing in the repo.'''
    repo, cache, docs = world

    def files():
        return {p.relative_to(cache).as_posix() for p in cache.rglob('*') if p.is_file()}
    before = files()
    hook(cache, '--run', 'r1', '--docs', str(docs))
    added = files() - before
    reports = {name for name in added if name.startswith('reports/')}
    assert len(reports) == 1
    assert sorted(added - reports) == [notice.LAST_CHECK, notice.DIGEST, notice.NOTICE]
    assert git(repo, 'status', '--porcelain') == ''


def no_manifest_repo(tmp_path, monkeypatch):
    '''cli pointed at a repo with a guide and no manifest: a real setup error.'''
    repo = fixture_repo(tmp_path / 'repo', {GUIDE_PATH: guide_text()})
    monkeypatch.setattr(cli, 'REPO', repo)


def crash(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError('boom')
    monkeypatch.setattr(cli, 'check', fail)


@pytest.mark.parametrize('failure, code', [
    pytest.param(None, 1, id='normal-exit'),
    pytest.param(no_manifest_repo, 2, id='setup-error'),
    pytest.param(crash, 2, id='crash'),
])
def test_check_hook_renames_the_record_into_place_after_the_notice_and_its_digest(
        tmp_path, docs_dir, monkeypatch, failure, code):
    '''The handshake: last-check.json is written last of all, on every exit.'''
    cache = tmp_path / 'cache'
    if failure is None:
        monkeypatch.setattr(cli, 'REPO', drift_repo(tmp_path / 'repo', docs_dir))
        prime_cache(cache, docs_dir)
    elif failure is crash:
        monkeypatch.setattr(cli, 'REPO', drift_repo(tmp_path / 'repo', docs_dir))
        crash(monkeypatch)
    else:
        failure(tmp_path, monkeypatch)
    order = []
    real = notice.os.replace  # the global os module: other renames land here too

    def replace(src, dst):
        order.append((Path(dst).parent, Path(dst).name))
        real(src, dst)
    monkeypatch.setattr(notice.os, 'replace', replace)
    assert hook(cache, '--run', 'r1', '--docs', str(docs_dir)) == code
    written = (notice.NOTICE, notice.DIGEST, notice.LAST_CHECK)
    assert [entry for entry in order if entry[1] in written] == [(cache, name) for name in written]
    if failure is no_manifest_repo:
        assert f'{state.MANIFEST}: not found in main' in shown(cache)


def history_repo(tmp_path, monkeypatch):
    '''A repo holding R11.1's two old guides, then the anchored guide and its
    manifest but no baseline, with cli and baseline pointed at it. Its third
    commit stands in for 18b4a71, the commit that baseline.ANCHORED names.'''
    old = '\n'.join(line for line in guide_text().split('\n') if not line.startswith('<!-- cc: '))
    repo = fixture_repo(tmp_path / 'repo', {baseline.OLD_GUIDE_PATH: old.replace('Set `ALPHA_ENV`', 'Set `OLD`')})
    july = git(repo, 'rev-parse', 'HEAD').strip()
    write_tree(repo, {baseline.OLD_GUIDE_PATH: old})
    git(repo, 'commit', '-qam', 'refresh')
    refresh = git(repo, 'rev-parse', 'HEAD').strip()
    write_tree(repo, {GUIDE_PATH: guide_text(), state.MANIFEST: MANIFEST_TOML, state.CONFORMANCE: FIXTURE_CONFORMANCE})
    git(repo, 'add', '-A')
    git(repo, 'commit', '-qm', 'the anchored guide and its manifest')
    anchored = git(repo, 'rev-parse', 'HEAD').strip()
    monkeypatch.setattr(cli, 'REPO', repo)
    monkeypatch.setattr(baseline, 'ANCHORED', (anchored, GUIDE_PATH))
    monkeypatch.setattr(baseline, 'JULY', (july, '2.1.219'))
    monkeypatch.setattr(baseline, 'REFRESH', (refresh, '2.1.288'))
    return repo


def test_init_derives_changed_and_refuses_to_overwrite_without_force(tmp_path, docs_dir, monkeypatch, capsys):
    repo = history_repo(tmp_path, monkeypatch)
    cache = tmp_path / 'cache'
    argv = ('baseline', 'init', '--docs', str(docs_dir), '--release', '2.1.900', '--date', '2026-09-02')
    assert main(cache, *argv) == 0
    assert capsys.readouterr() == (f'wrote {state.BASELINE} from {docs_dir}; next: baseline stamp\n', '')
    assert dirty(repo) == [state.BASELINE]
    written = load(repo)
    assert {i: s['changed'] for i, s in written['sections'].items()} == {
        'alpha.overview': '2.1.219', 'alpha.reference': '2.1.288',
        'beta.overview': '2.1.219', 'beta.reference': '2.1.219'}
    assert main(cache, *argv) == 2
    assert capsys.readouterr() == ('', f'cc-guide: {state.BASELINE} exists; init rebuilds it from scratch'
                                       ' only with --force\n')
    assert main(cache, *argv, '--force') == 0


def test_init_takes_a_heading_edit_and_a_section_created_after_the_bootstrap(tmp_path, docs_dir, monkeypatch):
    '''S4: the guide at ANCHORED maps headings to IDs, so a heading edit and a
    later section in the working tree no longer refuse; the later section
    takes --release.'''
    repo = history_repo(tmp_path, monkeypatch)
    edited = guide_text().replace('### Reference ⚠\n<!-- cc: beta.reference', '### Beta reference\n<!-- cc: beta.reference')
    write_tree(repo, {GUIDE_PATH: with_extra(edited), state.MANIFEST: EXTRA_MANIFEST,
                      state.CONFORMANCE: FIXTURE_CONFORMANCE})
    assert main(tmp_path / 'cache', 'baseline', 'init', '--docs', str(docs_dir), '--release', '2.1.900',
                '--date', '2026-09-02') == 0
    written = load(repo)['sections']
    assert list(written) == ['alpha.overview', 'alpha.reference', 'alpha.extra', 'beta.overview', 'beta.reference']
    assert {i: s['changed'] for i, s in written.items()} == {
        'alpha.overview': '2.1.219', 'alpha.reference': '2.1.288', 'alpha.extra': '2.1.900',
        'beta.overview': '2.1.219', 'beta.reference': '2.1.219'}


@pytest.mark.parametrize('ref, path', [
    pytest.param(None, 'no/such/guide.md', id='path-the-commit-lacks'),
    pytest.param('0' * 40, GUIDE_PATH, id='commit-the-clone-lacks'),
])
def test_init_names_the_anchored_reference_a_clone_lacks(tmp_path, docs_dir, monkeypatch, capsys, ref, path):
    '''The guide at ANCHORED is read from git, by the constant's own path: a
    reference the clone lacks refuses, naming it, and writes nothing. The
    working-tree guide and manifest.toml's path are never the fallback.'''
    repo = history_repo(tmp_path, monkeypatch)
    ref = ref or baseline.ANCHORED[0]
    monkeypatch.setattr(baseline, 'ANCHORED', (ref, path))
    assert main(tmp_path / 'cache', 'baseline', 'init', '--docs', str(docs_dir), '--release', '2.1.900',
                '--date', '2026-09-02') == 2
    assert capsys.readouterr() == ('', f'cc-guide: R11.1 needs {ref}:{path}, which this clone lacks'
                                       ' (a shallow clone?)\n')
    assert dirty(repo) == []


def test_init_without_docs_needs_the_bootstrap_snapshot_directory(tmp_path, monkeypatch, capsys):
    repo = history_repo(tmp_path, monkeypatch)
    cache = tmp_path / 'cache'
    assert main(cache, 'baseline', 'init') == 2
    assert capsys.readouterr() == ('', f"cc-guide: {state.snapshot_docs(cache, '2.1.288')}: no snapshot directory\n")
    assert dirty(repo) == []


@pytest.mark.parametrize('flag, value, message', [
    ('--release', '2.1.x', "--release '2.1.x' is not a release label"),
    ('--date', '20260902', "--date '20260902' is not a YYYY-MM-DD date"),
    ('--date', '2026-W36-3', "--date '2026-W36-3' is not a YYYY-MM-DD date"),
])
def test_init_refuses_a_bad_release_or_date_up_front(world, capsys, flag, value, message):
    repo, cache, folder = world
    (repo / state.BASELINE).unlink()  # so the --force guard is not what refuses
    assert main(cache, 'baseline', 'init', '--docs', str(folder), flag, value) == 2
    assert capsys.readouterr() == ('', f'cc-guide: baseline init: {message}\n')
    assert not (repo / state.BASELINE).exists()


def test_init_without_docs_takes_only_the_bootstrap_release(world, capsys):
    repo, cache, _ = world
    (repo / state.BASELINE).unlink()
    assert main(cache, 'baseline', 'init', '--release', '2.1.902') == 2
    assert capsys.readouterr() == ('', 'cc-guide: baseline init: without --docs it reads the 2.1.288 bootstrap'
                                       ' snapshot, so --release must be 2.1.288\n')


def changed_fields(old, new):
    out = {f'sections.{i}.{k}' for i in old['sections'] for k in old['sections'][i]
           if old['sections'][i][k] != new['sections'][i][k]}
    out |= {f'groups.{g}' for g in old['groups'] if old['groups'][g] != new['groups'][g]}
    return out | ({'llms'} if old['llms'] != new['llms'] else set())


def test_advance_writes_only_the_named_sections_checked_and_leaves_the_stamp(world, capsys):
    repo, cache, _ = world
    before = load(repo)
    assert main(cache, 'baseline', 'advance', 'beta.overview', '--to', '2.1.902') == 0
    assert dirty(repo) == [state.BASELINE]
    assert changed_fields(before, load(repo)) == {'sections.beta.overview.checked'}
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert main(cache, 'baseline', 'advance', *GUIDE_IDS, '--to', '2.1.902') == 0
    # the stamp states the reference release, so advancing every section's checked leaves it as it was
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')


def test_advancing_a_reference_only_section_leaves_its_label_stale(world, capsys):
    repo, cache, _ = world
    (repo / state.CONFORMANCE).write_text(FIXTURE_CONFORMANCE.replace("'beta.overview', ", ''))
    assert main(cache, 'baseline', 'stamp') == 0
    assert main(cache, 'lint') == 0
    git(repo, 'commit', '-qam', 'beta.overview is reference only')
    capsys.readouterr()
    assert main(cache, 'baseline', 'advance', 'beta.overview', '--to', '2.1.902') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n',
                                   'the stamp region is now stale: run baseline stamp\n')
    assert main(cache, 'baseline', 'stamp') == 0
    assert main(cache, 'lint') == 0


def test_audited_writes_only_the_groups_audited_and_checked(world, capsys):
    repo, cache, _ = world
    before = load(repo)
    assert main(cache, 'baseline', 'audited', 'alpha', today=date(2026, 10, 4)) == 0
    assert dirty(repo) == [state.BASELINE]
    assert changed_fields(before, load(repo)) == {
        'sections.alpha.overview.audited', 'sections.alpha.overview.checked',
        'sections.alpha.reference.audited', 'sections.alpha.reference.checked'}
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')  # beta's sections still hold the oldest dates
    assert main(cache, 'baseline', 'audited', 'beta', today=date(2026, 10, 4)) == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n',
                                   'the stamp region is now stale: run baseline stamp\n')


def test_audited_to_records_the_named_release_and_refuses_one_the_changelog_lacks(world, capsys):
    '''m7 (final review): settle names the audit packet's head with --to, so
    a fetch after the packet was built never moves the audit past what the
    verifier saw.'''
    repo, cache, _ = world
    assert main(cache, 'baseline', 'audited', 'alpha', '--to', '2.1.901', today=date(2026, 10, 4)) == 0
    written = load(repo)['sections']
    assert [written[sid][k] for sid in ('alpha.overview', 'alpha.reference') for k in ('audited', 'checked')] == [
        {'release': '2.1.901', 'date': '2026-10-04'}] * 4
    capsys.readouterr()
    before = (repo / state.BASELINE).read_bytes()
    assert main(cache, 'baseline', 'audited', 'beta', '--to', '2.1.950') == 2
    assert capsys.readouterr() == ('', 'cc-guide: 2.1.950 is not a release in the newest cached changelog\n')
    assert (repo / state.BASELINE).read_bytes() == before


def test_accept_writes_only_the_named_sections_hash_and_changed(world):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    git(repo, 'commit', '-qam', 'edit the guide')
    before = load(repo)
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--editorial') == 0
    assert changed_fields(before, load(repo)) == {'sections.alpha.overview.text_hash'}
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--substantive') == 0
    assert changed_fields(before, load(repo)) == {'sections.alpha.overview.text_hash',
                                                  'sections.alpha.overview.changed'}
    assert load(repo)['sections']['alpha.overview']['changed'] == '2.1.902'
    assert dirty(repo) == [state.BASELINE]


def test_an_editorial_accept_needs_no_cached_changelog_but_a_substantive_one_does(world, tmp_path, capsys):
    repo, _, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    git(repo, 'commit', '-qam', 'edit the guide')
    empty = tmp_path / 'empty-cache'
    assert main(empty, 'baseline', 'accept', 'alpha.overview', '--substantive') == 2
    assert capsys.readouterr() == ('', 'cc-guide: no cached changelog: run check, or restore the 2.1.288 snapshot\n')
    assert dirty(repo) == []
    assert main(empty, 'baseline', 'accept', 'alpha.overview', '--editorial') == 0
    assert dirty(repo) == [state.BASELINE]
    assert main(empty, 'lint') == 0


def test_rebaseline_writes_the_baseline_and_a_cache_snapshot_only(world):
    repo, cache, folder = world
    write_tree(state.latest_docs(cache), {'tools.md': DOCS['tools.md'].replace('alpha jobs', 'alpha batches')})
    before = load(repo)
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 0
    assert dirty(repo) == [state.BASELINE]
    assert changed_fields(before, load(repo)) == {'groups.alpha'}
    snapshot = state.snapshot_docs(cache, '2.1.902')
    assert sorted(p.name for p in snapshot.iterdir()) == ['env-vars.md', 'tools.md']
    assert (snapshot / 'tools.md').read_bytes() == (state.latest_docs(cache) / 'tools.md').read_bytes()


def test_rebaseline_refuses_to_overwrite_a_snapshot_page_holding_other_text(world, capsys):
    repo, cache, _ = world
    latest = state.latest_docs(cache)
    write_tree(latest, {'tools.md': DOCS['tools.md'].replace('alpha jobs', 'alpha batches')})
    held = state.snapshot_docs(cache, '2.1.902') / 'tools.md'
    write_tree(state.snapshot_docs(cache, '2.1.902'), {'tools.md': DOCS['tools.md']})
    before = (repo / state.BASELINE).read_bytes()
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 2
    assert capsys.readouterr() == ('', f'cc-guide: tools: {held} already holds different text, which another'
                                       ' group may have baselined; it is never overwritten\n')
    assert held.read_text() == DOCS['tools.md']
    assert not (held.parent / 'env-vars.md').exists()  # nothing of the run was written
    assert (repo / state.BASELINE).read_bytes() == before
    write_tree(state.snapshot_docs(cache, '2.1.902'), {'tools.md': (latest / 'tools.md').read_text()})
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 0  # identical bytes are not a conflict
    assert (held.parent / 'env-vars.md').is_file()


def test_rebaseline_overwrites_an_mdx_snapshot_page_with_the_same_blocks(world):
    '''The 2.1.304 case (owner, 2026-10-20): the snapshot holds a page's MDX
    export and latest/ its Markdown export at the same release.'''
    repo, cache, _ = world
    write_tree(state.latest_docs(cache), {'tools.md': MARKDOWN_PAGE})
    held = state.snapshot_docs(cache, '2.1.902') / 'tools.md'
    write_tree(held.parent, {'tools.md': MDX_PAGE})
    assert main(cache, 'baseline', 'rebaseline', 'alpha', 'tools') == 0
    assert held.read_text() == MARKDOWN_PAGE
    assert dirty(repo) == [state.BASELINE]


def test_rebaseline_names_a_gone_block_from_the_cached_snapshot(world, capsys):
    repo, cache, _ = world
    write_tree(state.snapshot_docs(cache, '2.1.900'), {'tools.md': DOCS['tools.md']})
    write_tree(state.latest_docs(cache), {'tools.md': DOCS['tools.md'].replace('## Options', '## Flags')})
    assert main(cache, 'baseline', 'rebaseline', 'alpha', 'tools › Tools › Options › `--fast`') == 2
    assert capsys.readouterr() == ('', 'cc-guide: tools: also changed or gone since the baseline:'
                                       ' tools › Tools › Options; list them too, or rebaseline the whole page\n')
    assert dirty(repo) == []


def test_stamp_writes_only_the_guides_stamp_region(world):
    repo, cache, _ = world
    for group in ('alpha', 'beta'):
        main(cache, 'baseline', 'audited', group, today=date(2026, 10, 4))
    git(repo, 'commit', '-qam', 'audit')
    assert main(cache, 'baseline', 'stamp') == 0
    assert dirty(repo) == [GUIDE_PATH]
    diff = [l for l in git(repo, 'diff', '-U0').splitlines() if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    assert diff == ['-> Checked against the Claude Code docs and changelog through 2.1.900 on 2026-09-02; '
                    'oldest full re-verification 2026-09-02, at 2.1.900.',
                    '+> Checked against the Claude Code docs and changelog through 2.1.900 on 2026-09-02; '
                    'oldest full re-verification 2026-10-04, at 2.1.902.']


def test_rehash_reads_the_cached_snapshots_and_writes_only_the_baseline(world, capsys):
    repo, cache, folder = world
    assert main(cache, 'baseline', 'rehash') == 2
    assert capsys.readouterr() == ('', 'cc-guide: tools in alpha: no 2.1.900 snapshot to re-derive its blocks'
                                       ' from\n')
    snapshot = state.snapshot_docs(cache, '2.1.900')
    write_tree(snapshot, {**DOCS, 'tools.md': MDX_PAGE})
    assert main(cache, 'baseline', 'rehash') == 2
    assert capsys.readouterr().err == ('cc-guide: tools in alpha (2.1.900 snapshot): 3 baselined block(s) match'
                                       ' neither parse of the snapshot; rebaseline the page instead\n')
    write_tree(snapshot, DOCS)
    assert main(cache, 'baseline', 'rehash') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert dirty(repo) == []
    assert sorted(p.name for p in snapshot.iterdir()) == sorted(DOCS)


def test_rebaseline_without_a_fetch_is_one_error_line(world, tmp_path, capsys):
    repo, _, _ = world
    assert main(tmp_path / 'empty-cache', 'baseline', 'rebaseline', 'alpha') == 2
    assert capsys.readouterr() == ('', 'cc-guide: no latest fetch: run check first\n')
    assert dirty(repo) == []


def test_rebaseline_never_writes_the_bootstrap_snapshot(world, capsys):
    repo, cache, folder = world
    prime_cache(cache, folder, head='2.1.288')
    snapshot = state.snapshot_docs(cache, '2.1.288')
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {snapshot} is the bootstrap snapshot, which is never'
                                       ' written (R2.6): run check to fetch a newer release first\n')
    assert not snapshot.exists()
    assert dirty(repo) == []


def test_rebaseline_head_refuses_a_latest_fetch_at_another_release(world, capsys):
    '''Plan 49's decision D2: a session start's refresh, or any other check,
    can refetch latest/ after a packet was built. settle passes the packet's
    head as --head, so rebaseline refuses to hash docs no review read: it
    names both releases and writes nothing. At the packet's own head it runs
    as before, with the flag after the refs, as settle prints it.'''
    repo, cache, _ = world
    write_tree(state.latest_docs(cache), {'tools.md': DOCS['tools.md'].replace('alpha jobs', 'alpha batches')})
    before = (repo / state.BASELINE).read_bytes()
    assert main(cache, 'baseline', 'rebaseline', 'alpha', 'tools › Tools', '--head', '2.1.901') == 2
    assert capsys.readouterr() == ('', 'cc-guide: rebaseline --head 2.1.901: the latest fetch is at 2.1.902, so'
                                       ' latest/ no longer holds the docs reviewed at 2.1.901; skip this rebaseline,'
                                       ' and the next check compares its blocks again\n')
    assert (repo / state.BASELINE).read_bytes() == before
    assert not state.snapshot_docs(cache, '2.1.901').exists()
    assert not state.snapshot_docs(cache, '2.1.902').exists()
    assert main(cache, 'baseline', 'rebaseline', 'alpha', 'tools › Tools', '--head', '2.1.902') == 0
    assert dirty(repo) == [state.BASELINE]
    assert (state.snapshot_docs(cache, '2.1.902') / 'tools.md').is_file()


def test_rebaseline_head_hashes_the_generation_whose_record_it_read(world, tmp_path, monkeypatch):
    '''Plan 109's D11: a check that swaps latest/ between rebaseline's record
    read and its page reads must not make it hash the new fetch's pages under
    the old head. Both reads come from the one generation it resolved.'''
    repo, cache, docs_folder = world
    write_tree(state.latest_docs(cache), {'tools.md': DOCS['tools.md'].replace('alpha jobs', 'alpha batches')})
    baseline_bytes = (repo / state.BASELINE).read_bytes()
    assert main(cache, 'baseline', 'rebaseline', 'alpha', '--head', '2.1.902') == 0
    expected = (repo / state.BASELINE).read_bytes()
    assert expected != baseline_bytes
    (repo / state.BASELINE).write_bytes(baseline_bytes)
    shutil.rmtree(state.snapshot_docs(cache, '2.1.902').parent)

    newer = tmp_path / 'newer'
    write_tree(newer, {name: text for name, text in DOCS.items()})
    write_tree(newer, {'tools.md': DOCS['tools.md'].replace('alpha jobs', 'alpha gamma'),
                       'changelog.md': DOCS['changelog.md'].replace(
                           '<Update label="2.1.902"', '<Update label="2.1.903" description="October 3, 2026">\n'
                           '</Update>\n<Update label="2.1.902"')})
    real = cli.read_fetch_at

    def read_then_swap(root):
        record = real(root)
        check.live_docs(test_check.MANIFEST, cache, test_check.serving(newer), test_check.NOW)
        return record

    monkeypatch.setattr(cli, 'read_fetch_at', read_then_swap)
    assert main(cache, 'baseline', 'rebaseline', 'alpha', '--head', '2.1.902') == 0
    assert state.read_fetch(cache)['changelog_head'] == '2.1.903'
    assert (repo / state.BASELINE).read_bytes() == expected
    snapshot = state.snapshot_docs(cache, '2.1.902')
    assert b'alpha batches' in (snapshot / 'tools.md').read_bytes()
    assert b'alpha gamma' not in (snapshot / 'tools.md').read_bytes()


def test_a_malformed_or_empty_cached_changelog_exits_two(world, capsys):
    _, cache, _ = world
    changelog = state.latest_docs(cache) / 'changelog.md'
    changelog.write_text(changelog.read_text().replace('label="2.1.902"', 'label="2.1.x"'))
    assert main(cache, 'lint') == 2
    assert capsys.readouterr() == ('', f"cc-guide: {changelog}: line 8: not a release label: '2.1.x'\n")
    changelog.write_text('# Changelog\n')
    assert main(cache, 'lint') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {changelog}: no releases\n')


def test_stamp_without_a_stamp_region_is_one_error_line(world, capsys):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace(STAMP_OPEN + '\n', '').replace(STAMP_CLOSE + '\n', ''))
    assert main(cache, 'baseline', 'stamp') == 2
    assert capsys.readouterr() == ('', f'cc-guide: guide: needs one stamp region, a {STAMP_OPEN} line'
                                       f' then a {STAMP_CLOSE} line\n')


def test_an_emptied_baseline_is_one_error_line(world, capsys):
    repo, cache, _ = world
    emptied = load(repo)
    emptied['sections'] = {}
    (repo / state.BASELINE).write_text(json.dumps(emptied))
    assert main(cache, 'lint') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {state.BASELINE}: sections must hold at least one section\n')


def test_accepting_a_section_the_guide_no_longer_has_is_one_error_line(world, capsys):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('<!-- cc: alpha.overview -->', '<!-- cc: alpha.renamed -->'))
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--editorial') == 2
    assert capsys.readouterr() == ('', 'cc-guide: section IDs not in the guide: alpha.overview\n')
    assert dirty(repo) == [GUIDE_PATH]


def test_a_corrupt_fetch_record_is_one_error_line(world, capsys):
    _, cache, _ = world
    record = state.fetch_record(cache)
    record.write_text('{')
    with pytest.raises(json.JSONDecodeError) as cause:
        json.loads('{')
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {record}: not valid JSON ({cause.value}); delete it and run check\n')
    record.write_text('{}')
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {record}: names no changelog_head release;'
                                       ' delete it and run check\n')


def test_non_utf8_cached_docs_are_one_error_line(world, capsys):
    repo, cache, _ = world
    page = state.latest_docs(cache) / 'tools.md'
    page.write_bytes(b'\xff\xfe')
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {page}: not UTF-8 text (invalid start byte at byte 0)\n')
    changelog = state.latest_docs(cache) / 'changelog.md'
    changelog.write_bytes(b'\xff\xfe')
    assert main(cache, 'lint') == 2
    assert capsys.readouterr() == ('', f'cc-guide: {changelog}: not UTF-8 text (invalid start byte at byte 0)\n')
    assert dirty(repo) == []


def test_a_crash_exits_two_never_one(world, monkeypatch, capsys):
    '''R6.9: an unexpected exception must not read as 1, "due".'''
    _, cache, _ = world

    def crash(*args):
        raise RuntimeError('boom')
    monkeypatch.setattr(cli, 'run_lint', crash)
    assert main(cache, 'lint') == 2
    out, err = capsys.readouterr()
    lines = err.splitlines()
    assert (out, lines[0], lines[-1]) == ('', 'Traceback (most recent call last):', 'RuntimeError: boom')
    monkeypatch.setattr(cli, 'default_cache', crash)
    assert cli.main(['lint']) == 2
    out, err = capsys.readouterr()
    lines = err.splitlines()
    assert (out, lines[0], lines[-1]) == ('', 'Traceback (most recent call last):', 'RuntimeError: boom')


def test_bookkeeping_alone_brings_check_to_exit_zero(world):
    '''Validation 1: after a manual review, the Stage 1 subcommands clear
    every due item, in R8.8's order, with no Stage 3 skill.'''
    repo, cache, folder = world
    write_tree(folder, {'events.md': DOCS['events.md'].replace('fires on beta', 'fires on gamma')})
    prime_cache(cache, folder)
    today = date(2026, 10, 5)
    check_args = ('check', '--worktree', '--docs', str(folder))
    assert main(cache, *check_args, today=today) == 1
    assert main(cache, 'baseline', 'rebaseline', 'beta', today=today) == 0
    assert main(cache, 'baseline', 'advance', *GUIDE_IDS, '--to', '2.1.902', today=today) == 0
    assert main(cache, 'baseline', 'audited', 'alpha', today=today) == 0
    assert main(cache, 'baseline', 'stamp', today=today) == 0
    assert main(cache, 'lint', today=today) == 0
    # The bookkeeping leaves no block finding, but the reference release still trails: a move is due until it moves.
    assert main(cache, *check_args, today=today) == 1
    assert main(cache, *check_args, today=date(2026, 9, 8)) == 0
    assert main(cache, 'check', '--docs', str(folder), today=today) == 1


def test_packets_with_nothing_to_triage_exits_zero_and_writes_nothing(world, capsys):
    '''m5 (final review): every section checked through the head and no
    block finding is no packet, and exit 0.'''
    repo, cache, _ = world
    s = state.parse_baseline((repo / state.BASELINE).read_text())
    s['triaged'] = {'release': '2.1.902', 'date': '2026-10-04'}
    (repo / state.BASELINE).write_text(state.dump_baseline(s))
    assert main(cache, 'packets', '--triage') == 0
    assert capsys.readouterr() == ('nothing to triage: no untriaged release\n', '')
    assert main(cache, 'packets', '--triage', '--blocks') == 0
    assert capsys.readouterr() == ('nothing to triage: no untriaged release and no block finding\n', '')
    assert not (cache / 'packets').exists()
    assert main(cache, 'packets', '--audit', '--blocks') == 2
    assert capsys.readouterr() == ('', 'cc-guide: --blocks goes with --triage\n')


def test_baseline_triaged_from_a_settled_triage_writes_only_the_cursor_and_pending(world, tmp_path, capsys):
    repo, cache, _ = world
    before = load(repo)
    folder = tmp_path / 'settled'
    folder.mkdir()
    (folder / 'settled.json').write_text(json.dumps(
        {'mode': 'triage', 'triaged_to': '2.1.902', 'pending': ['beta.overview'], 'reference_only': [],
         'cleared': [], 'held': [], 'advances': [], 'rows': {}}))
    assert main(cache, 'baseline', 'triaged', '--from', str(folder), today=date(2026, 10, 4)) == 0
    assert capsys.readouterr().out == f'updated {state.BASELINE}\n'
    after = load(repo)
    assert dirty(repo) == [state.BASELINE]
    assert changed_fields(before, after) == set()
    assert (after['triaged'], after['pending']) == ({'release': '2.1.902', 'date': '2026-10-04'}, ['beta.overview'])
    assert main(cache, 'baseline', 'triaged', '--from', str(tmp_path / 'nope')) == 2
    assert capsys.readouterr() == ('', f"cc-guide: {tmp_path / 'nope' / 'settled.json'}: not found; run settle on "
                                       'the triage packet first\n')


def set_cursor(repo, release, pending=()):
    s = load(repo)
    s['triaged'] = {'release': release, 'date': '2026-10-04'}
    s['pending'] = list(pending)
    (repo / state.BASELINE).write_text(state.dump_baseline(s))
    git(repo, 'commit', '-qam', 'a triage cursor')


def test_baseline_move_sets_the_reference_and_holds_what_it_is_told_to(world, capsys):
    repo, cache, _ = world
    set_cursor(repo, '2.1.902', ['alpha.overview'])
    before = load(repo)
    assert main(cache, 'baseline', 'move', '--to', '2.1.902', '--hold', 'beta.overview', today=date(2026, 10, 5)) == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n',
                                   'the stamp region is now stale: run baseline stamp\n')
    after = load(repo)
    assert dirty(repo) == [state.BASELINE]
    assert after['reference'] == {'release': '2.1.902', 'date': '2026-10-05'}
    assert (after['triaged'], after['advances']) == (before['triaged'], [])
    assert after['pending'] == ['alpha.overview', 'beta.overview']
    assert changed_fields(before, after) == {f'sections.{sid}.checked' for sid in ('alpha.reference', 'beta.reference')}
    assert main(cache, 'baseline', 'stamp') == 0
    assert 'through 2.1.902 on 2026-10-05; 2 sections held below it;' in (repo / GUIDE_PATH).read_text()


def test_baseline_move_leaves_a_reference_only_section_unmoved(world, capsys):
    repo, cache, _ = world
    (repo / state.CONFORMANCE).write_text("[[check]]\nsections = ['alpha.overview', 'alpha.reference', 'beta.overview']\n")
    git(repo, 'commit', '-qam', 'beta.reference is reference only')
    set_cursor(repo, '2.1.902')
    before = load(repo)
    assert main(cache, 'baseline', 'move', '--to', '2.1.902') == 0
    assert changed_fields(before, load(repo)) == {f'sections.{sid}.checked'
                                                  for sid in ('alpha.overview', 'alpha.reference', 'beta.overview')}
    assert main(cache, 'baseline', 'move', '--to', '2.1.902', '--hold', 'beta.reference') == 2
    assert 'beta.reference is reference only' in capsys.readouterr().err


def test_baseline_move_refuses_a_target_past_the_cursor_or_outside_the_changelog(world, capsys):
    repo, cache, _ = world
    before = (repo / state.BASELINE).read_text()
    assert main(cache, 'baseline', 'move', '--to', '2.1.902') == 2
    assert capsys.readouterr() == ('', 'cc-guide: triage through 2.1.902 first\n')
    assert main(cache, 'baseline', 'move', '--to', '2.1.950') == 2
    assert capsys.readouterr() == ('', 'cc-guide: 2.1.950 is not a release in the newest cached changelog\n')
    assert (repo / state.BASELINE).read_text() == before


def test_add_writes_only_the_new_entry_and_lint_passes_with_no_stamp(world, capsys):
    '''Drift R12.2 write set, and Review Focus 2.'''
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()))
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST)
    git(repo, 'commit', '-qam', 'a section created after init')
    before = load(repo)
    assert main(cache, 'baseline', 'add', 'alpha.extra') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert dirty(repo) == [state.BASELINE]
    after = load(repo)
    assert set(after['sections']) - set(before['sections']) == {'alpha.extra'}
    assert changed_fields(before, after) == set()
    assert after['cited'] == before['cited']
    assert main(cache, 'lint') == 0


def test_add_refuses_without_a_cached_changelog_or_with_a_broken_citation(world, tmp_path, capsys):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()))
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST)
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\nexit 0\n# cc-guide: alpha.overview @2.1.902\n'})
    before = (repo / state.BASELINE).read_bytes()
    assert main(tmp_path / 'empty-cache', 'baseline', 'add', 'alpha.extra') == 2
    assert capsys.readouterr() == ('', 'cc-guide: no cached changelog: run check, or restore the 2.1.288 snapshot\n')
    assert main(cache, 'baseline', 'add', 'alpha.extra') == 2
    assert capsys.readouterr() == ('', (
        'cc-guide: baseline add needs every citation to parse (R2.4); fix these first:\n'
        'hooks/gate.sh:3: a citation goes on a line before the first line of code (R4.1)\n'))
    assert (repo / state.BASELINE).read_bytes() == before


def test_a_section_created_after_init_reaches_check_exit_zero(world, capsys):
    '''Review Focus 3: S1's flow. The new section's `PIPE_ENV` selects one more
    env-vars block, which check reports as new until rebaseline settles it.'''
    repo, cache, folder = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()))
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST)
    check_args = ('check', '--worktree', '--docs', str(folder))
    assert main(cache, 'baseline', 'add', 'alpha.extra') == 0
    capsys.readouterr()
    assert main(cache, *check_args) == 0  # a new block waits for the move
    assert ('  [alpha] new env-vars › Environment variables › `PIPE_ENV` (candidates: alpha.extra)'
            in capsys.readouterr().out.splitlines())
    assert main(cache, 'baseline', 'rebaseline', 'alpha') == 0
    assert main(cache, *check_args) == 0
    assert main(cache, 'lint') == 0


def test_add_takes_several_ids_and_needs_at_least_one(world, capsys):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()) + '\n## 3. Gamma\n<!-- cc: gamma.overview -->\n\nGamma.\n')
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST.replace(
        '[[exclusion]]', "[groups.gamma]\nsections = ['gamma.overview']\nterms = ['env-vars']\n\n[[exclusion]]"))
    (repo / state.CONFORMANCE).write_text(FIXTURE_CONFORMANCE.replace("'alpha.extra'", "'alpha.extra', 'gamma.overview'"))
    git(repo, 'commit', '-qam', 'two sections created after init')
    assert main(cache, 'baseline', 'add', 'gamma.overview', 'alpha.extra') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert dirty(repo) == [state.BASELINE]
    assert list(load(repo)['sections']) == ['alpha.overview', 'alpha.reference', 'alpha.extra', 'beta.overview',
                                            'beta.reference', 'gamma.overview']
    with pytest.raises(SystemExit) as stop:
        main(cache, 'baseline', 'add')
    assert stop.value.code == 2
    assert 'the following arguments are required: ids' in capsys.readouterr().err


def test_add_writes_the_entry_with_the_newest_cached_release_and_the_oldest_stamps(world):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()))
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST)
    git(repo, 'commit', '-qam', 'a section created after init')
    assert main(cache, 'baseline', 'add', 'alpha.extra') == 0
    entry = load(repo)['sections']['alpha.extra']
    assert entry['changed'] == '2.1.902'
    assert entry['checked'] == entry['audited'] == {'release': '2.1.900', 'date': '2026-09-02'}
    extra = next(s for s in guide_sections(with_extra(guide_text())) if s.id == 'alpha.extra')
    assert entry['text_hash'] == text_hash(extra.text)


def test_add_keeps_changed_above_a_citation_written_by_hand_before_it(world, capsys):
    '''`cite` refuses an ID that baseline.json lacks, so a citation to a new
    section is written by hand; add leaves it STALE (designer's call 3).'''
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()))
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST)
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.extra @2.1.902\nexit 0\n'})
    assert main(cache, 'baseline', 'add', 'alpha.extra') == 0
    assert load(repo)['sections']['alpha.extra']['changed'] == '2.1.902.1'
    capsys.readouterr()
    assert main(cache, 'lint') == 0
    assert capsys.readouterr() == ('', 'STALE hooks/gate.sh alpha.extra\n')


def test_add_stays_above_the_highest_of_several_hand_written_citations(world):
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()))
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST)
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.extra @2.1.901\nexit 0\n',
                 'hooks/later.sh': '#!/bin/sh\n# cc-guide: alpha.extra @2.1.903\nexit 0\n'})
    assert main(cache, 'baseline', 'add', 'alpha.extra') == 0
    assert load(repo)['sections']['alpha.extra']['changed'] == '2.1.903.1'


@pytest.mark.parametrize('ids, manifest_text, message', [
    (['alpha.nowhere'], EXTRA_MANIFEST, 'baseline add: not a guide anchor: alpha.nowhere'),
    (['alpha.extra'], MANIFEST_TOML, 'baseline add: in no manifest.toml group: alpha.extra'),
    (['alpha.overview'], EXTRA_MANIFEST, 'baseline add: already in baseline.json: alpha.overview'),
    (['alpha.extra', 'alpha.nowhere'], EXTRA_MANIFEST, 'baseline add: not a guide anchor: alpha.nowhere'),
], ids=['not-an-anchor', 'in-no-group', 'already-stored', 'second-id-bad'])
@pytest.mark.parametrize('empty_cache, files', [
    (True, {}),
    (False, {'hooks/gate.sh': '#!/bin/sh\nexit 0\n# cc-guide: alpha.overview @2.1.902\n'}),
], ids=['no-cached-changelog', 'broken-citation'])
def test_add_refuses_an_id_before_it_reads_the_cache_or_the_citations(world, tmp_path, capsys, ids, manifest_text,
                                                                      message, empty_cache, files):
    '''Fix round 1, from the plan's Global Constraints: a refusal checks in the
    table's order, so the three ID refusals come before no cached changelog
    and before a broken citation (a deliberate deviation from Step 4).'''
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(with_extra(guide.read_text()))
    (repo / state.MANIFEST).write_text(manifest_text)
    cited(repo, files)
    before = (repo / state.BASELINE).read_bytes()
    assert main(tmp_path / 'empty-cache' if empty_cache else cache, 'baseline', 'add', *ids) == 2
    assert capsys.readouterr() == ('', f'cc-guide: {message}\n')
    assert (repo / state.BASELINE).read_bytes() == before
    assert dirty(repo) == []


def test_add_leaves_the_guide_alone_even_when_its_stamp_region_is_stale(world, capsys):
    '''Spec :166: add writes baseline.json only. A stamp region that already
    lags baseline.json stays as it is, since `baseline stamp` regenerates it.'''
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    stale = guide_text('> Checked against the Claude Code docs and changelog through 2.1.899 on 2026-08-01;'
                       ' oldest full re-verification 2026-08-01, at 2.1.899.')
    guide.write_text(with_extra(stale))
    (repo / state.MANIFEST).write_text(EXTRA_MANIFEST)
    git(repo, 'commit', '-qam', 'a section created after init, under a stale stamp')
    before = guide.read_bytes()
    assert main(cache, 'baseline', 'add', 'alpha.extra') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert dirty(repo) == [state.BASELINE]
    assert guide.read_bytes() == before


def test_drop_writes_only_the_baseline_and_a_moved_oldest_needs_stamp(world, capsys):
    '''Drift R12.2 write set, and Review Focus 4: beta.reference alone holds
    the oldest audit, so dropping it moves the stamp.'''
    repo, cache, _ = world
    older = load(repo)
    older['sections']['beta.reference']['audited'] = {'release': '2.1.900', 'date': '2026-08-01'}
    (repo / state.BASELINE).write_text(state.dump_baseline(older))
    assert main(cache, 'baseline', 'stamp') == 0
    assert main(cache, 'lint') == 0
    git(repo, 'commit', '-qam', 'an older audit on beta.reference')
    guide = repo / GUIDE_PATH
    guide.write_text(without_beta_reference(guide.read_text()))
    (repo / state.MANIFEST).write_text(DROPPED_MANIFEST)
    git(repo, 'commit', '-qam', 'remove beta.reference')
    before = load(repo)
    capsys.readouterr()
    assert main(cache, 'baseline', 'drop', 'beta.reference') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n',
                                   'the stamp region is now stale: run baseline stamp\n')
    assert dirty(repo) == [state.BASELINE]
    after = load(repo)
    assert after['sections'] == {i: v for i, v in before['sections'].items() if i != 'beta.reference'}
    assert {k: after[k] for k in ('groups', 'llms', 'cited')} == {k: before[k] for k in ('groups', 'llms', 'cited')}
    assert main(cache, 'lint') == 1
    assert main(cache, 'baseline', 'stamp') == 0
    assert main(cache, 'lint') == 0


def test_drop_refuses_a_section_the_guide_still_has(world, capsys):
    repo, cache, _ = world
    assert main(cache, 'baseline', 'drop', 'beta.reference') == 2
    assert capsys.readouterr() == ('', 'cc-guide: baseline drop: still a guide anchor: beta.reference\n')
    assert dirty(repo) == []


def remove_beta_reference(repo):
    '''Commit beta.reference's removal from the guide, and from group beta in manifest.toml.'''
    guide = repo / GUIDE_PATH
    guide.write_text(without_beta_reference(guide.read_text()))
    (repo / state.MANIFEST).write_text(DROPPED_MANIFEST)
    git(repo, 'commit', '-qam', 'remove beta.reference')


def test_drop_leaves_the_guide_alone_even_when_its_stamp_region_is_stale(world, capsys):
    '''Spec :188: drop writes baseline.json only. A stamp region that already
    lags baseline.json stays as it is, since `baseline stamp` regenerates it.'''
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    stale = guide_text('> Checked against the Claude Code docs and changelog through 2.1.899 on 2026-08-01;'
                       ' oldest full re-verification 2026-08-01, at 2.1.899.')
    guide.write_text(without_beta_reference(stale))
    (repo / state.MANIFEST).write_text(DROPPED_MANIFEST)
    git(repo, 'commit', '-qam', 'remove beta.reference, under a stale stamp')
    before = guide.read_bytes()
    assert main(cache, 'baseline', 'drop', 'beta.reference') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert dirty(repo) == [state.BASELINE]
    assert guide.read_bytes() == before


@pytest.mark.parametrize('audited, stderr', [
    (None, ''),
    ({'release': '2.1.901', 'date': '2026-09-20'}, 'the stamp region is now stale: run baseline stamp\n'),
], ids=['nothing-moves', 'oldest-audited-moves'])
def test_drop_says_the_stamp_is_stale_when_the_oldest_audited_moves_and_not_otherwise(world, capsys, audited, stderr):
    '''Spec :190: a dropped section can hold the oldest `audited` as well as the
    oldest `checked`. beta.reference alone holds it in the second case.'''
    repo, cache, _ = world
    if audited:
        s = load(repo)
        for sid in ('alpha.overview', 'alpha.reference', 'beta.overview'):
            s['sections'][sid]['audited'] = audited
        (repo / state.BASELINE).write_text(state.dump_baseline(s))
        git(repo, 'commit', '-qam', 'audit three sections')
    remove_beta_reference(repo)
    capsys.readouterr()
    assert main(cache, 'baseline', 'drop', 'beta.reference') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', stderr)


def test_drop_edits_no_citing_file_and_the_editor_then_fixes_each_citation(world, capsys):
    '''Spec :187-190: drop takes the ID out of every cited map and edits no
    citing file; lint then reports each citation, and the editor fixes it and
    runs cite.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: beta.overview beta.reference @2.1.900\nexit 0\n',
                 'hooks/solo.sh': '#!/bin/sh\n# cc-guide: beta.reference @2.1.900\nexit 0\n'})
    assert main(cache, 'baseline', 'cite', 'hooks/gate.sh', 'hooks/solo.sh') == 0
    git(repo, 'commit', '-qam', 'record the citations')
    remove_beta_reference(repo)
    before = load(repo)
    assert sorted(before['cited']) == ['hooks/gate.sh', 'hooks/solo.sh']
    capsys.readouterr()
    assert main(cache, 'baseline', 'drop', 'beta.reference') == 0
    assert dirty(repo) == [state.BASELINE]
    assert load(repo)['cited'] == {'hooks/gate.sh': {'beta.overview': before['cited']['hooks/gate.sh']['beta.overview']}}
    capsys.readouterr()
    assert main(cache, 'lint') == 1
    assert capsys.readouterr() == ('hooks/gate.sh:2: cites beta.reference, which is not a guide section\n'
                                   'hooks/solo.sh:2: cites beta.reference, which is not a guide section\n', '')
    write_tree(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: beta.overview @2.1.900\nexit 0\n',
                      'hooks/solo.sh': '#!/bin/sh\n# cc-guide: alpha.overview @2.1.900\nexit 0\n'})
    assert main(cache, 'baseline', 'cite', 'hooks/gate.sh', 'hooks/solo.sh') == 0
    assert sorted(load(repo)['cited']) == ['hooks/gate.sh', 'hooks/solo.sh']
    assert main(cache, 'lint') == 0


def test_drop_reads_neither_the_cache_nor_the_citations(world, tmp_path, capsys):
    '''Unlike add, drop needs no release and no review stamp, so an empty cache
    and a citation that does not parse refuse nothing.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\nexit 0\n# cc-guide: alpha.overview @2.1.902\n'})
    remove_beta_reference(repo)
    capsys.readouterr()
    assert main(tmp_path / 'empty-cache', 'baseline', 'drop', 'beta.reference') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert dirty(repo) == [state.BASELINE]


def test_drop_takes_several_ids_and_leaves_the_groups_entry_of_a_group_that_left_the_manifest(world, capsys):
    repo, cache, _ = world
    (repo / GUIDE_PATH).write_text(NO_BETA_GUIDE)
    (repo / state.MANIFEST).write_text(NO_BETA_MANIFEST)
    git(repo, 'commit', '-qam', 'remove group beta')
    before = load(repo)
    assert main(cache, 'baseline', 'drop', 'beta.reference', 'beta.overview') == 0
    assert capsys.readouterr() == (f'updated {state.BASELINE}\n', '')
    assert dirty(repo) == [state.BASELINE]
    after = load(repo)
    assert list(after['sections']) == ['alpha.overview', 'alpha.reference']
    assert after['groups'] == before['groups']
    assert 'beta' in after['groups'] and after['groups']['beta']['blocks']
    assert main(cache, 'lint') == 0


def test_a_section_removed_from_the_guide_leaves_its_blocks_deselected_until_rebaseline(world, capsys):
    '''Spec :191-192: drop touches no group's blocks, so the next check reports
    the block that only the dropped section's terms selected as `deselected`
    (informational), and a full rebaseline of the group drops it.'''
    repo, cache, folder = world
    remove_beta_reference(repo)
    check_args = ('check', '--worktree', '--docs', str(folder))
    assert main(cache, 'baseline', 'drop', 'beta.reference') == 0
    capsys.readouterr()
    assert main(cache, 'lint') == 0
    assert main(cache, *check_args) == 0
    assert ('blocks: 0 changed, 0 missing, 0 new, 0 missing pages; 1 deselected (informational) (for the move)'
            in capsys.readouterr().out.splitlines())
    assert main(cache, 'baseline', 'rebaseline', 'beta') == 0
    capsys.readouterr()
    assert main(cache, *check_args) == 0
    assert ('blocks: 0 changed, 0 missing, 0 new, 0 missing pages; 0 deselected (informational) (for the move)'
            in capsys.readouterr().out.splitlines())
    assert main(cache, 'lint') == 0


@pytest.mark.parametrize('ids, removed, message', [
    (['beta.reference'], True, 'baseline drop: still in a manifest.toml group: beta.reference'),
    (['nowhere.one', 'beta.reference'], True, 'baseline drop: still in a manifest.toml group: beta.reference'),
    (['beta.reference', 'beta.overview', 'beta.reference'], False,
     'baseline drop: still a guide anchor: beta.reference, beta.overview'),
    (['nowhere.one', 'nowhere.two', 'nowhere.one'], False, 'unknown section IDs: nowhere.one, nowhere.two'),
], ids=['group-lists-it', 'group-beside-unknown', 'anchors-in-argument-order', 'unknown-once'])
def test_drop_refuses_with_one_error_line_and_writes_nothing(world, capsys, ids, removed, message):
    '''`removed`: the guide lost beta.reference while manifest.toml still lists it.'''
    repo, cache, _ = world
    if removed:
        guide = repo / GUIDE_PATH
        guide.write_text(without_beta_reference(guide.read_text()))
        git(repo, 'commit', '-qam', 'remove beta.reference from the guide only')
    before = (repo / state.BASELINE).read_bytes()
    assert main(cache, 'baseline', 'drop', *ids) == 2
    assert capsys.readouterr() == ('', f'cc-guide: {message}\n')
    assert (repo / state.BASELINE).read_bytes() == before
    assert dirty(repo) == []


def test_drop_refuses_to_leave_baseline_json_with_no_section(world, capsys):
    repo, cache, _ = world
    s = load(repo)
    s['sections'] = {'beta.reference': s['sections']['beta.reference']}
    (repo / state.BASELINE).write_text(state.dump_baseline(s))
    remove_beta_reference(repo)
    before = (repo / state.BASELINE).read_bytes()
    capsys.readouterr()
    assert main(cache, 'baseline', 'drop', 'beta.reference') == 2
    assert capsys.readouterr() == ('', 'cc-guide: baseline drop: would leave baseline.json with no section\n')
    assert (repo / state.BASELINE).read_bytes() == before


def test_drop_needs_at_least_one_id(world, capsys):
    _, cache, _ = world
    with pytest.raises(SystemExit) as stop:
        main(cache, 'baseline', 'drop')
    assert stop.value.code == 2
    assert 'the following arguments are required: ids' in capsys.readouterr().err


def test_the_repo_lints_clean(capsys):
    '''R5: the suite enforces the lint on the repo itself. HOME is isolated,
    so no changelog is cached and the release-label check is skipped.'''
    assert cli.main(['lint']) == 0, capsys.readouterr().out


def cited(repo, files):
    write_tree(repo, files)
    git(repo, 'add', '-A')
    git(repo, 'commit', '-qm', 'cite the guide')


def test_lint_prints_stale_on_stderr_and_lints_the_citations_at_its_ref(world, capsys):
    '''R5: STALE lines go to stderr and never change the exit; a misplaced
    citation is a violation; --ref reads the committed citations.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.overview alpha.reference @2.1.899\nexit 0\n'})
    assert main(cache, 'lint') == 0
    assert capsys.readouterr() == ('', 'STALE hooks/gate.sh alpha.overview\n')
    write_tree(repo, {'hooks/gate.sh': '#!/bin/sh\nexit 0\n# cc-guide: alpha.overview @2.1.899\n'})
    assert main(cache, 'lint') == 1
    assert capsys.readouterr().out == 'hooks/gate.sh:3: a citation goes on a line before the first line of code (R4.1)\n'
    assert main(cache, 'lint', '--ref', 'main') == 0


def test_cite_stamps_each_file_at_its_sections_highest_changed_and_writes_only_those_files(world, capsys):
    '''R7 cite: alpha.overview changed at 2.1.900 and alpha.reference at
    2.1.899, so a file citing both is stamped @2.1.900. Paths are read from
    the repo root, so a symlink is stamped at its target.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.overview alpha.reference @2.1.219\nexit 0\n',
                 'rules/style.md': '---\npaths: x\n# cc-guide: alpha.reference @2.1.219\n---\n'})
    (repo / '.claude').mkdir()
    (repo / '.claude' / 'style.md').symlink_to('../rules/style.md')
    git(repo, 'add', '-A')
    git(repo, 'commit', '-qm', 'link the rule')
    assert main(cache, 'baseline', 'cite', 'hooks/gate.sh', str(repo / '.claude' / 'style.md')) == 0
    assert capsys.readouterr().out == 'stamped hooks/gate.sh @2.1.900\nstamped rules/style.md @2.1.899\n'
    assert dirty(repo) == [state.BASELINE, 'hooks/gate.sh', 'rules/style.md']
    assert (repo / 'hooks/gate.sh').read_text() == (
        '#!/bin/sh\n# cc-guide: alpha.overview alpha.reference @2.1.900\nexit 0\n')
    h = {sid: v['text_hash'] for sid, v in load(repo)['sections'].items()}
    assert load(repo)['cited'] == {'hooks/gate.sh': {'alpha.overview': h['alpha.overview'],
                                                     'alpha.reference': h['alpha.reference']},
                                   'rules/style.md': {'alpha.reference': h['alpha.reference']}}
    assert main(cache, 'lint') == 0
    assert capsys.readouterr() == ('', '')


def test_cite_keeps_a_crlf_files_line_endings(world, capsys):
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\r\n# cc-guide: alpha.overview @2.1.0\r\nexit 0\r\n'})
    assert main(cache, 'baseline', 'cite', 'hooks/gate.sh') == 0
    data = (repo / 'hooks/gate.sh').read_bytes()
    assert data.count(b'\r\n') == 3 and data.count(b'\n') == 3
    assert b'@2.1.0' not in data
    capsys.readouterr()


def test_an_editorial_accept_leaves_its_citers_fresh(world, capsys):
    '''F6: an editorial accept moves each citer's recorded hash that matched
    the old text_hash to the new one, so it flags no citer.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.overview @2.1.219\nexit 0\n'})
    assert main(cache, 'baseline', 'cite', 'hooks/gate.sh') == 0
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--editorial') == 0
    capsys.readouterr()
    assert main(cache, 'lint') == 0
    assert capsys.readouterr().err == ''


def merged(repo, *branches):
    '''Merge each branch into main in turn. A conflict fails git, and so the
    test; a merge must also leave the tree clean.'''
    git(repo, 'checkout', '-q', 'main')
    for branch in branches:
        git(repo, 'merge', '-q', '--no-edit', branch)
        assert git(repo, 'status', '--porcelain') == ''


@pytest.mark.parametrize('order', ['accept-first', 'cite-first'])
def test_two_branches_that_collide_on_a_stamp_leave_the_file_stale_in_either_merge_order(world, capsys, order):
    '''#93 and #94 on the fixture, whose newest release is 2.1.902: one branch
    cites a file at 2.1.902 while another accepts a substantive change to a
    section it cites, whose `changed` also becomes 2.1.902. The stamp rule
    alone calls the merged file fresh; the recorded hash does not.'''
    repo, cache, _ = world
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('| `BETA_ENV` | on |', '| `BETA_ENV` | off |'))
    assert main(cache, 'baseline', 'accept', 'beta.overview', '--substantive') == 0
    assert main(cache, 'baseline', 'stamp') == 0
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.overview beta.overview @2.1.900\nexit 0\n'})
    git(repo, 'checkout', '-qb', 'cite')
    assert main(cache, 'baseline', 'cite', 'hooks/gate.sh') == 0
    git(repo, 'commit', '-qam', 'cite the gate')
    git(repo, 'checkout', '-q', 'main')
    git(repo, 'checkout', '-qb', 'accept')
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--substantive') == 0
    assert main(cache, 'baseline', 'stamp') == 0
    git(repo, 'commit', '-qam', 'accept alpha')
    merged(repo, *(['accept', 'cite'] if order == 'accept-first' else ['cite', 'accept']))
    assert (repo / 'hooks/gate.sh').read_text() == (
        '#!/bin/sh\n# cc-guide: alpha.overview beta.overview @2.1.902\nexit 0\n')
    assert load(repo)['sections']['alpha.overview']['changed'] == '2.1.902'
    capsys.readouterr()
    assert main(cache, 'lint') == 0
    assert 'STALE hooks/gate.sh alpha.overview' in capsys.readouterr().err.splitlines()


def test_two_branches_that_cite_different_files_merge_cleanly(world, capsys):
    '''`cited` is sorted by path, one key per line, so two branches that cite
    different files edit different lines of baseline.json.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.overview @2.1.219\nexit 0\n'})
    assert main(cache, 'baseline', 'cite', 'hooks/gate.sh') == 0
    git(repo, 'commit', '-qam', 'cite the gate')
    for branch, path, text in (('one', 'hooks/a.sh', '#!/bin/sh\n# cc-guide: alpha.reference @2.1.219\nexit 0\n'),
                               ('two', 'rules/z.md', '---\npaths: x\n# cc-guide: beta.overview @2.1.219\n---\n')):
        git(repo, 'checkout', '-q', 'main')
        git(repo, 'checkout', '-qb', branch)
        cited(repo, {path: text})
        assert main(cache, 'baseline', 'cite', path) == 0
        git(repo, 'commit', '-qam', f'cite {path}')
    merged(repo, 'one', 'two')
    assert list(load(repo)['cited']) == ['hooks/a.sh', 'hooks/gate.sh', 'rules/z.md']
    capsys.readouterr()
    assert main(cache, 'lint') == 0
    assert capsys.readouterr().err == ''


def test_cite_refuses_a_file_the_lint_never_reads_and_stamps_a_symlink_and_its_target_once(world, capsys):
    '''A stamp on a file the lint's scan skips would never be checked
    (deferred: `baseline cite` stamps files `lint` never reads).'''
    repo, cache, _ = world
    cited(repo, {'rules/style.md': '---\npaths: x\n# cc-guide: alpha.reference @2.1.219\n---\n',
                 'specs/notes.md': '<!-- cc-guide: alpha.overview @2.1.219 -->\n'})
    (repo / '.claude').mkdir()
    (repo / '.claude' / 'style.md').symlink_to('../rules/style.md')
    write_tree(repo, {'hooks/new.sh': '#!/bin/sh\n# cc-guide: alpha.overview @2.1.219\n'})
    assert main(cache, 'baseline', 'cite', 'rules/style.md', '.claude/style.md') == 0
    assert capsys.readouterr().out == 'stamped rules/style.md @2.1.899\n'
    for name in ('hooks/new.sh', 'specs/notes.md'):
        assert main(cache, 'baseline', 'cite', 'rules/style.md', name) == 2
        assert capsys.readouterr() == ('', f'cc-guide: {name}: the lint never reads it (untracked, or under specs/,'
                                           ' runtimes/ or review/), so its stamp would never be checked\n')
    assert main(cache, 'baseline', 'cite', '../outside.sh') == 2
    assert capsys.readouterr() == ('', f'cc-guide: ../outside.sh: not a file in {repo}\n')


@pytest.mark.parametrize('files, args, message', [
    ({'hooks/gate.sh': '#!/bin/sh\nexit 0\n'}, ['hooks/gate.sh'], 'hooks/gate.sh: carries no citation'),
    ({'hooks/gate.sh': '#!/bin/sh\n# cc-guide: gamma.overview @2.1.219\n'}, ['hooks/gate.sh'],
     'hooks/gate.sh: unknown section IDs: gamma.overview'),
    ({'hooks/gate.sh': '#!/bin/sh\nexit 0\n# cc-guide: alpha.overview @2.1.219\n'}, ['hooks/gate.sh'],
     'hooks/gate.sh:3: a citation goes on a line before the first line of code (R4.1)'),
    ({}, ['hooks/none.sh'], 'hooks/none.sh: not found in the working tree'),
    ({}, ['/etc/hosts'], '/etc/hosts: not a file in {repo}'),
], ids=['uncited', 'unknown-id', 'misplaced', 'absent', 'outside'])
def test_cite_refuses_with_one_error_line_and_writes_nothing(world, capsys, files, args, message):
    repo, cache, _ = world
    good = {'hooks/ok.sh': '#!/bin/sh\n# cc-guide: alpha.overview @2.1.219\n'}
    cited(repo, {**good, **files})
    assert main(cache, 'baseline', 'cite', 'hooks/ok.sh', *args) == 2
    assert capsys.readouterr() == ('', f'cc-guide: {message.format(repo=repo)}\n')
    assert dirty(repo) == []


def test_a_substantive_accept_keeps_changed_above_every_citers_stamp(world):
    '''R2.4: a citer already stamped at the newest release forces a fourth
    component, so the new `changed` still flags it.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.overview @2.1.902\n'})
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--substantive') == 0
    assert load(repo)['sections']['alpha.overview']['changed'] == '2.1.902.1'


def test_a_substantive_accept_refuses_while_a_citation_is_broken(world, capsys):
    '''R2.4: a citation that does not parse yields no stamp for `changed` to
    exceed, so the accept refuses until the lint passes, and writes nothing.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\nexit 0\n# cc-guide: alpha.overview @2.1.902\n'})
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--substantive') == 2
    assert capsys.readouterr() == ('', (
        'cc-guide: a substantive accept needs every citation to parse (R2.4); fix these first:\n'
        'hooks/gate.sh:3: a citation goes on a line before the first line of code (R4.1)\n'))
    assert dirty(repo) == [GUIDE_PATH]


def test_a_two_part_stamp_is_a_lint_violation_so_no_accept_reaches_it(world, capsys):
    '''R2.4: a stamp of two parts parsed and linted clean, then crashed a
    substantive accept: next_changed, given 3.0 above every release, indexes a
    fourth part it lacks. The stamp is malformed now, so lint names it and the
    accept refuses with one error and writes nothing but the edit.'''
    repo, cache, _ = world
    cited(repo, {'hooks/gate.sh': '#!/bin/sh\n# cc-guide: alpha.overview @3.0\nexit 0\n'})
    malformed = f'hooks/gate.sh:2: malformed citation; the form is {HASH_FORM}\n'
    assert main(cache, 'lint') == 1
    assert capsys.readouterr() == (malformed, '')
    guide = repo / GUIDE_PATH
    guide.write_text(guide.read_text().replace('Alpha uses', 'Alpha now uses'))
    assert main(cache, 'baseline', 'accept', 'alpha.overview', '--substantive') == 2
    assert capsys.readouterr() == ('', 'cc-guide: a substantive accept needs every citation to parse (R2.4);'
                                       f' fix these first:\n{malformed}')
    assert dirty(repo) == [GUIDE_PATH]


def test_probes_passes_the_newest_cached_release_and_its_flags(world, monkeypatch, capsys):
    repo, cache, _ = world
    seen = {}

    def fake_run(root, cache_dir, claude, **given):
        seen.update(root=root, cache=cache_dir, claude=claude, **given)
        return 1, ['agent-tools: ERROR: no init event']
    monkeypatch.setattr(probes, 'run', fake_run)
    assert main(cache, 'probes', '--claude', 'bin/claude', '--only', 'agent-tools', '--allow-old') == 1
    assert (seen['root'], seen['cache'], seen['claude'], seen['newest']) == (
        repo, cache, Path.cwd() / 'bin' / 'claude', '2.1.902')
    assert (seen['only'], seen['force'], seen['move'], seen['allow_old']) == (['agent-tools'], False, False, True)
    assert capsys.readouterr().out == 'agent-tools: ERROR: no init event\n'


@pytest.mark.parametrize('argv, error', [
    (['probes'], 'the following arguments are required: --claude'),
    (['probes', '--claude', 'c', '--only', 'a', '--force'], 'argument --force: not allowed with argument --only'),
    (['probes', '--claude', 'c', '--move', '--force'], 'argument --force: not allowed with argument --move'),
], ids=['no-claude', 'only-and-force', 'move-and-force'])
def test_probes_needs_claude_and_takes_one_of_only_force_or_move(world, argv, error, capsys):
    '''argparse names the missing or clashing option. A parser without the
    subcommand says `invalid choice: 'probes'` instead, so each case also
    fails before the subcommand exists.'''
    with pytest.raises(SystemExit) as exit_:
        main(world[1], *argv)
    assert exit_.value.code == 2
    assert error in capsys.readouterr().err


def test_probes_move_is_passed_through(world, monkeypatch):
    seen = {}
    monkeypatch.setattr(probes, 'run', lambda root, cache_dir, claude, **given: seen.update(given) or (0, []))
    assert main(world[1], 'probes', '--claude', 'c', '--move') == 0
    assert (seen['move'], seen['force'], seen['only']) == (True, False, None)


def test_probes_expands_a_tilde_in_claude(world, isolated_home, monkeypatch):
    seen = []

    def fake_run(root, cache_dir, claude, **given):
        seen.append(claude)
        return 0, ['probes: none due']
    monkeypatch.setattr(probes, 'run', fake_run)
    assert main(world[1], 'probes', '--claude', '~/bin/claude') == 0
    assert seen == [isolated_home / 'bin' / 'claude']


def test_probes_without_a_cached_changelog_is_a_setup_error(tmp_path, capsys):
    assert main(tmp_path / 'empty-cache', 'probes', '--claude', 'c') == 2
    assert capsys.readouterr().err == 'cc-guide: no cached changelog: run check, or restore the 2.1.288 snapshot\n'


def test_binaries_exits_two_when_no_claude_is_found(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv('PATH', str(tmp_path))
    assert main(tmp_path / 'cache', 'binaries') == 2
    assert capsys.readouterr().err == 'cc-guide: no claude binary on PATH or in the Desktop app bundle\n'


@pytest.fixture
def claude_on_path(tmp_path, isolated_home, monkeypatch):
    '''A claude that prints its version, then one that prints none, on PATH
    in that order, with no Desktop app bundle under the isolated home.'''
    found = []
    for folder, body in (('bin1', "echo '2.1.303 (Claude Code)'"), ('bin2', 'echo hello')):
        claude = tmp_path / folder / 'claude'
        claude.parent.mkdir()
        claude.write_text(f'#!/bin/sh\n{body}\n')
        claude.chmod(0o755)
        found.append(claude)
    monkeypatch.setenv('PATH', os.pathsep.join(str(c.parent) for c in found))
    return found


@pytest.fixture
def no_default_cache(monkeypatch):
    def refuse():
        raise RuntimeError('default_cache was called')
    monkeypatch.setattr(cli, 'default_cache', refuse)


def test_binaries_prints_each_candidate_and_exits_zero(tmp_path, claude_on_path, capsys):
    first, second = claude_on_path
    assert main(tmp_path / 'cache', 'binaries') == 0
    assert capsys.readouterr() == (f'2.1.303  {first}  (PATH)\nversion unknown  {second}  (PATH)\n', '')


def test_binaries_never_computes_the_cache(claude_on_path, no_default_cache):
    assert cli.main(['binaries']) == 0


@pytest.mark.parametrize('command, code', [('quotes --in', 0), ('settle', 2)])
def test_quotes_and_settle_never_compute_the_cache(tmp_path, monkeypatch, capsys, no_default_cache, command, code):
    '''An empty stdin leaves quotes nothing to find. An empty folder is no
    packet, which settle refuses as a setup error, not as a crash.'''
    monkeypatch.setattr(sys, 'stdin', io.StringIO(''))
    assert cli.main([*command.split(), str(tmp_path)]) == code
    assert 'default_cache was called' not in capsys.readouterr().err


def test_the_registry_names_exactly_the_probes_that_probes_py_runs():
    '''R10.1: manifest.toml registers each probe, and probes.py runs it. One
    registered on either side alone fails here, before a live run finds it.'''
    manifest = state.parse_manifest((cli.REPO / state.MANIFEST).read_text(encoding='utf-8'))
    assert sorted(manifest.probes) == sorted(probes.PROBE_RUNS)


def format3_text(repo):
    '''The world repo's baseline, written back as a format-3 file: its sections as they were, the cursor keys gone.'''
    raw = load(repo)
    for key in ('reference', 'triaged', 'pending', 'advances'):
        del raw[key]
    raw['format'] = 3
    raw['sections']['beta.reference']['checked'] = {'release': '2.1.903', 'date': '2026-09-04'}
    return json.dumps(raw, indent=1, ensure_ascii=False) + '\n'


def test_baseline_upgrade_writes_format_4_and_prints_the_cursor(world, capsys):
    repo, cache, _ = world
    (repo / state.BASELINE).write_text(format3_text(repo))
    assert main(cache, 'baseline', 'upgrade') == 0
    written = load(repo)
    assert list(written)[:5] == ['format', 'reference', 'triaged', 'pending', 'advances']
    assert (written['format'], written['pending']) == (4, ['alpha.overview', 'alpha.reference', 'beta.overview'])
    assert written['reference']['release'] == '2.1.900' and written['triaged']['release'] == '2.1.903'
    assert state.parse_baseline((repo / state.BASELINE).read_text()) == written
    ref, tri = written['reference'], written['triaged']
    assert capsys.readouterr() == (f"reference {ref['release']} {ref['date']}; triaged {tri['release']} {tri['date']};"
                                   f' pending {len(written["pending"])}\n', '')


@pytest.mark.parametrize('fmt', [4, 5])
def test_baseline_upgrade_refuses_any_format_but_3(world, capsys, fmt):
    repo, cache, _ = world
    raw = load(repo)
    raw['format'] = fmt
    text = json.dumps(raw, indent=1) + '\n'
    (repo / state.BASELINE).write_text(text)
    assert main(cache, 'baseline', 'upgrade') == 2
    assert capsys.readouterr() == ('', f'cc-guide: baseline upgrade: {state.BASELINE} is format {fmt}, not 3\n')
    assert (repo / state.BASELINE).read_text() == text


def test_baseline_upgrade_refuses_a_baseline_that_is_not_json_or_an_object(world, capsys):
    repo, cache, _ = world
    for text in ('{', '[]'):
        (repo / state.BASELINE).write_text(text)
        assert main(cache, 'baseline', 'upgrade') == 2
        assert capsys.readouterr().err.startswith('cc-guide: ')
        assert (repo / state.BASELINE).read_text() == text


@pytest.mark.parametrize('literal', ['3.0', 'true', '"3"', 'null'])
def test_baseline_upgrade_takes_only_the_integer_3(world, capsys, literal):
    repo, cache, _ = world
    text = '{"format": %s}\n' % literal
    (repo / state.BASELINE).write_text(text)
    assert main(cache, 'baseline', 'upgrade') == 2
    assert capsys.readouterr().err.startswith('cc-guide: baseline upgrade: ')
    assert (repo / state.BASELINE).read_text() == text


def test_check_passes_the_real_finder_the_path_and_the_home_and_prints_the_guards_line(world, monkeypatch, capsys):
    repo, cache, docs = world
    asked = []

    def finder(path_env, home):
        asked.append((path_env, home))
        return [probes.Candidate(Path('/new/claude'), Path('/new/claude'), '2.1.345', 'PATH')]
    monkeypatch.setattr(probes, 'newest_binaries', finder)
    path_env = os.environ['PATH'] + os.pathsep + '/some/bin'
    monkeypatch.setenv('PATH', path_env)
    assert cli.main(['--cache', str(cache), 'check', '--docs', str(docs)], today=date(2026, 9, 5),
                    now=HOOK_NOW, version_text={}.get) == 0
    assert asked == [(path_env, Path.home())]
    # the fixture manifest has no guard probe, so the binary owes none
    assert 'guards: none due' in capsys.readouterr().out.splitlines()
