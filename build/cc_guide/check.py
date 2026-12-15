'''`check`: fetch the docs when the changelog head moved, compare each group's
selected blocks with the baseline, list the releases after the triage
cursor and the files citing each flagged section, and report what is due (drift spec R6). For
`--hook` (R6.10), notice.py turns the report into the session-start notice;
packets.py builds R6.11's packets from these parts.'''
import contextlib
import hashlib
import http.client
import json
import os
import secrets
import shutil
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Callable, NamedTuple

from blocks import SEP, block_hash, candidates, key_hash, key_names, page_blocks, select
from docs import CHANGELOG, LLMS, Release, is_platform, page_file, page_url, parse_changelog, parse_llms, version_key
from guide import by_section, read_citations
from lint import lint, stale_by_section
from tiers import read_reference_only
from state import (BASELINE, DIVERGES, ERROR, GENERATION_PREFIX, LATEST, MANIFEST, PASS, PROBES, Manifest, ProbeRow,
                   SetupError, Snapshot, Source, block_namer, citing_files, fetch_record_in, group_terms, latest_dir,
                   no_snapshot, parse_baseline, parse_manifest, parse_probes, read_fetch_at, read_utf8, snapshot_text)

USER_AGENT = 'agent-skills-cc-guide/1 (Claude Code docs drift check)'
TIMEOUT = 30
ATTEMPTS = 2  # R6.4: one retry
HTTP_OK, HTTP_NOT_FOUND = 200, 404
WORKERS = 8
STAGING_GRACE = 3600  # seconds: a younger generation folder may be another check's staging folder
TEMP_NAME_BYTES = 8   # random bytes in the hidden temp link's name
Fetch = Callable[[str], tuple[int, bytes]]


class FetchError(Exception):
    '''A request that failed twice, or answered other than 200 or 404.'''


def http_get(url: str) -> tuple[int, bytes]:
    '''R6.4: a GET with a 30-second timeout and one retry, sending a
    User-Agent that names the tool and nothing personal. A 404 returns
    (404, b''); any other failure raises FetchError.'''
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    error = ''
    for _ in range(ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as exc:
            if exc.code == HTTP_NOT_FOUND:
                return HTTP_NOT_FOUND, b''
            error = f'HTTP {exc.code}'
        except (OSError, http.client.HTTPException) as exc:
            error = str(exc)
    raise FetchError(f'{url}: {error}')


def utf8(body: bytes) -> str | None:
    '''A fetched body as UTF-8 text, or None when it is not.'''
    try:
        return body.decode('utf-8')
    except UnicodeDecodeError:
        return None


class Docs(NamedTuple):
    changelog: str
    llms: str
    pages: dict[str, str | None]  # mapped page -> text, None when absent
    origin: str                   # 'live' or the --docs directory
    errors: list[str]
    unread: set[str]              # pages whose fetch failed; never compared


def releases_of(changelog_text: str, where: str = 'changelog') -> list[Release]:
    '''The changelog's releases, newest first. A changelog that does not
    parse, or holds no release, is a SetupError naming where it was read.'''
    try:
        releases = parse_changelog(changelog_text)
    except ValueError as exc:
        raise SetupError(f'{where}: {exc}') from None
    if not releases:
        raise SetupError(f'{where}: no releases')
    return releases


def offline_docs(manifest: Manifest, folder: Path) -> Docs:
    '''R6.1 --docs: the docs read from a local directory, named as the cache
    names them. A page file that is absent is a missing page; an llms.txt
    that lists no code page is a SetupError, since every code page would
    read as missing.'''
    def read(name: str) -> str | None:
        path = folder / name
        return read_utf8(path) if path.is_file() else None
    changelog, llms = read(CHANGELOG), read(LLMS)
    if changelog is None or llms is None:
        raise SetupError(f'{folder}: needs {CHANGELOG} and {LLMS}')
    if not parse_llms(llms):
        raise SetupError(f'{folder / LLMS}: lists no code pages')
    return Docs(changelog, llms, {p: read(page_file(p)) for p in manifest.pages()},
                str(folder), [], set())


def live_docs(manifest: Manifest, cache: Path, fetch: Fetch, now: datetime) -> Docs:
    '''R6.3-R6.4 as plan 109 amends them: fetch the changelog and llms.txt;
    then every mapped page if the changelog head moved since the last fetch,
    else only the mapped pages the current generation lacks. Each run builds
    a generation of its own, seeded from the current one when the head is
    unchanged and empty when it moved (D4), writes fetch.json in it last, and
    then swaps latest to it, so latest names one finished fetch. A page
    answered 404 or not fetched is left out, so a later run fetches it again.
    An llms.txt that lists no code page is a FetchError, raised before the
    cache changes; a run that fails after that leaves latest as it was.'''
    current = latest_dir(cache)
    record = read_fetch_at(current)
    previous = record['changelog_head'] if record else None
    fetched = {}
    for name, url in ((CHANGELOG, manifest.sources['changelog']), (LLMS, manifest.sources['llms'])):
        status, body = fetch(url)
        if status != HTTP_OK:
            raise FetchError(f'{url}: HTTP {status}')
        text = utf8(body)
        if text is None:
            raise FetchError(f'{url}: not UTF-8 text')
        fetched[name] = text
    if not parse_llms(fetched[LLMS]):
        raise FetchError(f"{manifest.sources['llms']}: lists no code pages")
    head = releases_of(fetched[CHANGELOG])[0].label
    pages = manifest.pages()
    cache.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=GENERATION_PREFIX, dir=cache))
    folder = staging / 'docs'
    swapped = False
    try:
        if head == previous and (current / 'docs').is_dir():
            shutil.copytree(current / 'docs', folder)
        else:
            folder.mkdir()
        todo = pages if head != previous else [p for p in pages if not (folder / page_file(p)).is_file()]

        def get(page: str):
            try:
                return page, fetch(page_url(page, manifest.sources)), None
            except FetchError as exc:
                return page, None, str(exc)
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            results = list(pool.map(get, todo))
        errors, unread = [], set()
        for page, got, error in results:
            if error is None and got[0] not in (HTTP_OK, HTTP_NOT_FOUND):
                error = f'{page_url(page, manifest.sources)}: HTTP {got[0]}'
            if error is None and got[0] == HTTP_OK and utf8(got[1]) is None:
                error = f'{page_url(page, manifest.sources)}: not UTF-8 text'
            if error is not None:
                errors.append(error)
                unread.add(page)
            elif got[0] == HTTP_OK:
                (folder / page_file(page)).write_bytes(got[1])
        for name, text in fetched.items():
            (folder / name).write_text(text, encoding='utf-8')
        fetch_record_in(staging).write_text(json.dumps({'fetched_at': now.isoformat(timespec='seconds'),
                                                        'changelog_head': head}, indent=1) + '\n', encoding='utf-8')
        swap_latest(cache, staging)
        swapped = True
    finally:
        if not swapped and latest_dir(cache) != staging:
            shutil.rmtree(staging, ignore_errors=True)
    texts = {p: read_utf8(folder / page_file(p)) if (folder / page_file(p)).is_file() else None for p in pages}
    return Docs(fetched[CHANGELOG], fetched[LLMS], texts, 'live', errors, unread)


def swap_latest(cache: Path, generation: Path) -> None:
    '''D3: point the latest link at generation, a folder in cache, by one
    os.replace of a link made under a hidden temp name, so a reader finds the
    old generation or the new one, never neither. A real latest/ folder, as
    caches before plan 109 hold, is first renamed aside as a generation: a
    one-time migration with a short gap. Then prune every generation but the
    new one and the one it replaced, which a reader may have just resolved.
    Touch the replaced one first: prune_generations ages a folder by its
    mtime, so one last written over STAGING_GRACE ago would go in the next
    swap, however soon that comes. One already gone, as a hand-made dangling
    link leaves, is skipped.'''
    link = cache / LATEST
    keep = {generation}
    if link.is_symlink():
        keep.add(latest_dir(cache))
    elif link.is_dir():
        aside = Path(tempfile.mkdtemp(prefix=GENERATION_PREFIX, dir=cache))
        os.replace(link, aside)
        keep.add(aside)
    temp = cache / f'.{LATEST}-{secrets.token_hex(TEMP_NAME_BYTES)}'
    temp.symlink_to(generation.name)
    os.replace(temp, link)
    for replaced in keep - {generation}:
        with contextlib.suppress(FileNotFoundError):
            os.utime(replaced)
    prune_generations(cache, keep, time.time())


def prune_generations(cache: Path, keep: set[Path], now_epoch: float) -> None:
    '''Remove each generation folder not in keep whose mtime is at least
    STAGING_GRACE before now_epoch. A younger one may be another check's
    staging folder. One a concurrent check removed meanwhile is skipped.'''
    kept = {p.name for p in keep}
    for path in cache.iterdir():
        if not path.name.startswith(GENERATION_PREFIX) or path.name in kept:
            continue
        try:
            age = now_epoch - path.stat().st_mtime
        except FileNotFoundError:
            continue
        if age >= STAGING_GRACE:
            shutil.rmtree(path, ignore_errors=True)


class Finding(NamedTuple):
    group: str
    kind: str               # changed, missing, new or missing-page
    page: str
    key: str | None         # None for a missing page
    candidates: list[str]
    key_hash: str | None    # the key as baseline.json stores it (R2.3); None for a missing page

    def ref(self) -> str:
        return self.page if self.key is None else self.page + SEP + self.key


def compare(manifest: Manifest, state: dict, terms: dict, docs: Docs,
            snapshot: Snapshot = no_snapshot) -> tuple[list[Finding], dict]:
    '''R6.5 and R3.7: per group, the changed, missing and new blocks and the
    missing pages, each with its candidate sections, plus the deselected
    blocks for information. A baselined block whose text changed is changed
    even when no longer selected; only an unchanged one is deselected. A page
    absent from llms.txt (code pages) or from the docs is missing; its blocks
    are not compared one by one. The baseline keys blocks by key hash (R2.3),
    so a block gone from the page is named from `snapshot`, else by its hash.'''
    slugs = parse_llms(docs.llms)
    findings: list[Finding] = []
    deselected: dict[str, list[str]] = {}
    for gid, group in manifest.groups.items():
        sec_terms = terms[gid]
        watched = set().union(*sec_terms.values())
        base = state['groups'].get(gid, {}).get('blocks', {})
        name = block_namer(state, gid, snapshot)
        info: list[str] = []
        for page, mark in group.pages.items():
            if page in docs.unread:
                continue
            text = docs.pages.get(page)
            if text is None or (not is_platform(page) and page not in slugs):
                findings.append(Finding(gid, 'missing-page', page, None, list(sec_terms), None))
                continue
            found = page_blocks(text)
            live = key_names(found)
            chosen = set(select(found, mark, watched))
            old = base.get(page, {})
            for kh, recorded in old.items():
                key = live.get(kh)
                if key is None:
                    gone = name(page, kh)
                    # A block named only by its hash matches no term: every section is a candidate.
                    cands = list(sec_terms) if gone == kh else candidates(gone, '', sec_terms)
                    findings.append(Finding(gid, 'missing', page, gone, cands, kh))
                elif block_hash(found[key]) != recorded:
                    findings.append(Finding(gid, 'changed', page, key, candidates(key, found[key], sec_terms), kh))
                elif key not in chosen:
                    info.append(page + SEP + key)
            for key in found:
                if key in chosen and key_hash(key) not in old:
                    findings.append(Finding(gid, 'new', page, key, candidates(key, found[key], sec_terms),
                                            key_hash(key)))
        for page in base:
            if page not in group.pages:
                info += [page + SEP + name(page, kh) for kh in base[page]]
        deselected[gid] = info
    return findings, deselected


def untriaged(state: dict, releases: list[Release]) -> list[str]:
    '''The releases after the triage cursor, oldest first (upkeep spec
    section 2).'''
    cursor = version_key(state['triaged']['release'])
    return [r.label for r in reversed(releases) if version_key(r.label) > cursor]


def release_notes(releases: list[Release], pending: set[str], terms: dict) -> dict:
    '''Every bullet of each untriaged release, with the sections whose terms
    it contains marked as hints only (R6.6).'''
    flat = {sid: t for group in terms.values() for sid, t in group.items()}
    return {r.label: {'bullets': [{'text': b, 'hints': [sid for sid, t in flat.items() if any(x in b for x in t)]}
                                  for b in r.bullets]}
            for r in reversed(releases) if r.label in pending}


def due_changelog(state: dict, releases: list[Release], days: int, today: date) -> dict | None:
    '''R6.7: the batch is due once a release is newer than the triage
    cursor and the cursor last moved at least `days` ago. The changelog
    gives no release dates (owner, 2026-10-20). It never sets the exit.'''
    after = untriaged(state, releases)
    if not after:
        return None
    last = date.fromisoformat(state['triaged']['date'])
    due_from = last + timedelta(days=days)
    return {'releases': len(after), 'oldest': after[0], 'last_triage': last.isoformat(),
            'due_from': due_from.isoformat(), 'due': today >= due_from}


def due_move(state: dict, releases: list[Release], days: int, today: date) -> dict:
    '''The move clock: `days` after the reference release's date, a move is
    due once some release is newer than the reference release.'''
    ref = state['reference']
    ahead = sum(1 for r in releases if version_key(r.label) > version_key(ref['release']))
    due_from = date.fromisoformat(ref['date']) + timedelta(days=days)
    return {'reference': ref['release'], 'ahead': ahead, 'due_from': due_from.isoformat(),
            'due': today >= due_from and ahead > 0}


def next_audit(manifest: Manifest, state: dict) -> str:
    '''The group the next audit targets: the oldest `audited` date, ties in
    manifest order. An audit has no clock of its own; it runs at the move.'''
    def day(sid: str) -> date:
        return date.fromisoformat(state['sections'][sid]['audited']['date'])
    groups = {gid: min(day(s) for s in g.sections if s in state['sections'])
              for gid, g in manifest.groups.items() if any(s in state['sections'] for s in g.sections)}
    return min(groups, key=groups.get)


def guards_due(manifest: Manifest, rows: list[ProbeRow], version: str) -> list[str]:
    '''The guard probes whose last row at `version` is not a PASS (or that
    have none), in manifest order. A later DIVERGES or ERROR makes it due again.'''
    last = {r.probe: r.outcome for r in rows if version_key(r.version) == version_key(version)}
    return [pid for pid in manifest.guards if last.get(pid) != PASS]


def due_guards(manifest: Manifest, rows: list[ProbeRow], found: list) -> list[dict]:
    '''One entry per version among the binaries `found` (probes.Candidate)
    that has a guard probe due, with the first path seen at that version.'''
    out: dict[str, dict] = {}
    for binary in found:
        if binary.version is None or binary.version in out:
            continue
        due = guards_due(manifest, rows, binary.version)
        if due:
            out[binary.version] = {'version': binary.version, 'path': str(binary.path), 'probes': due}
    return list(out.values())


def unsettled(manifest: Manifest, rows: list[ProbeRow], ids) -> list[dict]:
    '''R10.5: each probe in `ids` whose last DIVERGES or ERROR has no later
    PASS, since ERROR is never a pass. A probe with no row is not unsettled.'''
    out = []
    for pid in ids:
        if pid not in manifest.probes:
            continue
        pending: list[str] = []
        for r in rows:
            if r.probe == pid:
                pending = [] if r.outcome == PASS else pending + [r.outcome]
        if pending:
            word = DIVERGES if DIVERGES in pending else ERROR
            out.append({'probe': pid, 'why': f'{word} with no later PASS'})
    return out


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def check(source: Source, cache: Path, *, docs_dir: Path | None, today: date, now: datetime,
          fetch: Fetch, binaries: Callable[[], list] = lambda: []) -> tuple[int, dict, Path]:
    '''Run R6 against one set of inputs: (exit code, report, report path).
    Exit 0 when nothing is due, 1 when something is, 2 on an error. Writes
    only under the cache, never inside the repo (R6.10).'''
    manifest_text = source.require(MANIFEST)
    manifest = parse_manifest(manifest_text)
    baseline_text = source.require(BASELINE)
    state = parse_baseline(baseline_text)
    guide_text = source.require(manifest.guide)
    rows = parse_probes(source.read(PROBES))
    terms = group_terms(manifest, guide_text)
    files = citing_files(source, manifest.guide)
    citations, _ = read_citations(files)
    errors: list[str] = []
    try:
        docs = offline_docs(manifest, docs_dir) if docs_dir else live_docs(manifest, cache, fetch, now)
    except FetchError as exc:
        docs = None
        errors.append(str(exc))
    releases = releases_of(docs.changelog) if docs else None
    report: dict = {'generated_at': now.isoformat(timespec='seconds'), 'inputs': source.label,
                    'docs': docs.origin if docs else None,
                    'hashes': {'manifest': sha256(manifest_text), 'baseline': sha256(baseline_text),
                               'guide': sha256(guide_text)}}
    violations, notes = lint(guide_text, manifest, state, read_reference_only(source, manifest, guide_text),
                             {r.label for r in releases} if releases else None, files)
    report['lint'] = {'violations': violations, 'notes': notes}
    report['stale'] = stale_by_section(citations, state)
    guards = unsettled(manifest, rows, manifest.guards)
    others = unsettled(manifest, rows, [p for p in manifest.probes if p not in manifest.guards])
    due = {'lint': len(violations), 'unsettled_guards': guards, 'guards': due_guards(manifest, rows, binaries())}
    at_move = {'audit': next_audit(manifest, state), 'probes': others}
    if docs is not None:
        errors += docs.errors
        findings, deselected = compare(manifest, state, terms, docs, partial(snapshot_text, cache))
        pending = untriaged(state, releases)
        slugs = parse_llms(docs.llms)
        cited = by_section(citations)
        flagged = {sid for f in findings for sid in f.candidates}
        report.update({
            'latest_release': releases[0].label,
            'findings': {gid: [f._asdict() for f in findings if f.group == gid] for gid in manifest.groups},
            'deselected': deselected,
            'citing': {sid: [c.path for c in cited.get(sid, [])] for sid in state['sections'] if sid in flagged},
            'llms': {'added': sorted(slugs - set(state['llms'])), 'removed': sorted(set(state['llms']) - slugs)},
            'untriaged': pending,
            'releases': release_notes(releases, set(pending), terms),
        })
        at_move['blocks'] = len(findings)
        due['changelog'] = due_changelog(state, releases, manifest.cadence['changelog_days'], today)
        due['move'] = due_move(state, releases, manifest.cadence['move_days'], today)
    # R6.3: the due rules always run. The next audit needs only the baseline, so a failed fetch keeps it.
    report['due'] = due
    report['at_move'] = at_move
    report['advances'] = state['advances']
    report['errors'] = errors
    anything = due['lint'] or (due.get('move') or {}).get('due') or due['unsettled_guards']
    code = 2 if errors else 1 if anything else 0
    report['exit'] = code
    path = cache / 'reports' / f'{sha256(baseline_text)[:12]}.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    return code, report, path


def summary(report: dict, path: Path) -> list[str]:
    '''The human-readable summary check prints (R6.8).'''
    due = report['due']
    lines = [f"cc-guide check: inputs from {report['inputs']}; docs {report['docs'] or 'unavailable'}"
             + (f"; changelog head {report['latest_release']}" if 'latest_release' in report else '')]
    violations = report['lint']['violations']
    lines.append('lint: clean' if not violations else f'lint: {len(violations)} violation(s), due')
    lines += [f'  {v}' for v in violations]
    stale = report['stale']
    files = {name for paths in stale.values() for name in paths}
    lines.append('stale citations: none' if not stale else
                 f'stale citations: {len(files)} file(s) under {len(stale)} section(s), informational')
    lines += [f"  {sid}: {', '.join(paths)}" for sid, paths in stale.items()]
    if 'findings' in report:
        kinds = [f for group in report['findings'].values() for f in group]
        counts = {k: sum(1 for f in kinds if f['kind'] == k) for k in ('changed', 'missing', 'new', 'missing-page')}
        lines.append(f"blocks: {counts['changed']} changed, {counts['missing']} missing, {counts['new']} new, "
                     f"{counts['missing-page']} missing pages"
                     f"; {sum(map(len, report['deselected'].values()))} deselected (informational) (for the move)")
        lines += [f"  [{f['group']}] {f['kind']} {Finding(**f).ref()}"
                  f" (candidates: {', '.join(f['candidates'])})" for f in kinds]
        citing = {sid: paths for sid, paths in report['citing'].items() if paths}
        if citing:
            lines.append('files citing a candidate section:')
            lines += [f"  {sid}: {', '.join(paths)}" for sid, paths in citing.items()]
        llms = report['llms']
        lines.append(f"llms.txt since the baseline: {len(llms['added'])} added, {len(llms['removed'])} removed")
        batch = due['changelog']
        lines.append('changelog: nothing untriaged' if batch is None else
                     f"changelog: {batch['releases']} release(s) untriaged, oldest {batch['oldest']}; "
                     f"last triage {batch['last_triage']}; batch due from {batch['due_from']}"
                     + (', due' if batch['due'] else ''))
        move = due['move']
        lines.append(f"move: {move['ahead']} release(s) past the reference release {move['reference']}; "
                     f"cap due from {move['due_from']}" + (', due' if move['due'] else ''))
    advances = report['advances']
    lines.append(f'advances: {len(advances)} waiting')
    lines += [f"  {a['item']} -> {a['artifact']}: {a['line']}" for a in advances]
    lines.append(f"audit: next at the move: {report['at_move']['audit']}")
    probes = report['at_move']['probes']
    lines.append('probes at the move: none unsettled' if not probes else
                 'probes at the move: ' + '; '.join(f"{p['probe']} ({p['why']})" for p in probes))
    lines.append('guards: none due' if not due['guards'] else
                 'guards: ' + '; '.join(f"{', '.join(g['probes'])} due on {g['version']} at {g['path']}"
                                        for g in due['guards']))
    if due['unsettled_guards']:
        lines.append('unsettled guard probes: ' + '; '.join(f"{p['probe']} ({p['why']})"
                                                         for p in due['unsettled_guards']))
    lines += [f'error: {e}' for e in report['errors']]
    lines.append({0: 'nothing due', 1: 'something is due', 2: 'error'}[report['exit']] + f'; report {path}')
    return lines
