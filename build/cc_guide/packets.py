'''`packets`: the files /cc-guide hands its verifier (drift spec R6.11, R8.2).

A packet is a directory. Its index.json names the mode, the items the
verifier answers for and where each kind of quote is checked; `settle`
reads it back beside the verifier's report.md. Its Markdown files hold what
the verifier reads. The guide is copied whole, so a line number in a packet
is a line number in the guide. Packets hold docs text, so they live under
the cache, never in a checkout.

The inputs are check --worktree's: the working tree, and the docs and
snapshots check left in the cache. Packets never fetch: run check first.
'''
import difflib
import json
import re
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import NamedTuple

from blocks import page_blocks
from check import Docs, Finding, compare, offline_docs, release_notes, releases_of, untriaged
from docs import CHANGELOG, Release, page_file, version_key
from guide import read_citations, sections
from lint import stale_citations
from state import (BASELINE, MANIFEST, Manifest, SetupError, Source, baselined_text, citing_files, copy_to_snapshot,
                   covered_files, group_terms, latest_dir, parse_baseline, parse_manifest, read_fetch_at,
                   snapshot_text)
from tiers import read_reference_only

INDEX = 'index.json'
REPORT = 'report.md'
SETTLED = 'settled.json'
GUIDE = 'guide.md'
BLOCKS = 'blocks.md'
RELEASES = 'releases.md'
SECTIONS = 'sections.md'
COVERED = 'covered'
NOTHING_PENDING = 'nothing pending'
BLOCK_KINDS = ('changed', 'missing', 'new')
RANGE = 20  # the releases after the triage cursor one triage packet takes, when more are untriaged
BACKTICK_RUN_RE = re.compile(r'`+')


class World(NamedTuple):
    '''One run's inputs, read once.'''
    source: Source
    cache: Path
    manifest: Manifest
    state: dict
    guide: str
    terms: dict
    docs: Docs
    releases: list[Release]
    findings: list[Finding]
    head: str  # the latest fetch's changelog head
    now: datetime
    reference_only: list[str]  # the guide's reference-only sections (tiers.py), in guide order


def load(source: Source, cache: Path, now: datetime) -> World:
    '''check --worktree's inputs, with the docs read offline from latest/.'''
    manifest = parse_manifest(source.require(MANIFEST))
    state = parse_baseline(source.require(BASELINE))
    guide = source.require(manifest.guide)
    root = latest_dir(cache)  # one resolution: the record and the pages come from one fetch
    record = read_fetch_at(root)
    if record is None:
        raise SetupError('no latest fetch: run check --worktree first')
    docs = offline_docs(manifest, root / 'docs')
    terms = group_terms(manifest, guide)
    findings, _ = compare(manifest, state, terms, docs, partial(snapshot_text, cache))
    releases = releases_of(docs.changelog, str(root / 'docs' / CHANGELOG))
    return World(source, cache, manifest, state, guide, terms, docs, releases, findings, record['changelog_head'], now,
                 read_reference_only(source, manifest, guide))


def section_lines(guide_text: str) -> dict[str, tuple[int, int]]:
    '''Each anchored section's 1-based heading line and last line.'''
    found = sections(guide_text)
    ends = [s.line - 1 for s in found[1:]] + [len(guide_text.split('\n'))]
    return {s.id: (s.line, end) for s, end in zip(found, ends) if s.id}


def fenced(text: str) -> list[str]:
    '''text inside a backtick fence longer than any backtick run it holds.'''
    longest = max((len(m.group()) for m in BACKTICK_RUN_RE.finditer(text)), default=0)
    fence = '`' * max(3, longest + 1)
    return [fence, *text.split('\n'), fence]


def checkout_of(path: Path) -> Path | None:
    '''The checkout holding path: the nearest folder, path itself included,
    with a `.git`, a directory or a linked worktree's file.'''
    return next((p for p in (path, *path.parents) if (p / '.git').exists()), None)


def check_out(out: Path, repo: Path) -> None:
    '''Refuse a run's directory inside any checkout (spec Decision 10),
    since packets hold docs text: the repo's, the main checkout a worktree
    sits in, and any other. An existing one must be empty, so a report from
    an earlier run is never settled against a new packet. Writes nothing.'''
    where = out.resolve()
    inside = checkout_of(where) or (repo.resolve() if where.is_relative_to(repo.resolve()) else None)
    if inside is not None:
        raise SetupError(f'{out}: inside the checkout {inside}; packets hold docs text, so they live outside '
                         'every checkout')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SetupError(f'{out}: not an empty directory; packets never write over an earlier packet')


def new_dir(out: Path, repo: Path) -> Path:
    '''An empty directory for a run, once check_out allows it.'''
    check_out(out, repo)
    out.mkdir(parents=True, exist_ok=True)
    return out


def write_packet(world: World, out: Path, index: dict, files: dict[str, str | list[str]]) -> Path:
    new_dir(out, world.source.repo)
    for name, body in files.items():
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_text(body if isinstance(body, str) else '\n'.join(body) + '\n', encoding='utf-8')
    (out / INDEX).write_text(json.dumps(index, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    return out


def header(world: World, mode: str) -> dict:
    '''Every index's opening keys. `cache` is the cache the packet was built
    on, which settle names in its commands when it is not the default.'''
    return {'mode': mode, 'inputs': world.source.label, 'generated_at': world.now.isoformat(timespec='seconds'),
            'head': world.head, 'cache': str(world.cache.resolve())}


def page_holds(world: World) -> set[str]:
    '''The sections a missing page holds: it needs a manifest.toml edit.'''
    return {sid for f in world.findings if f.kind == 'missing-page' for sid in f.candidates}


def block_item(world: World, item: str, f: Finding) -> tuple[dict, list[str]]:
    '''One block finding's index entry and its blocks.md lines: its current
    text, and its baselined text read from the page's snapshot by key hash,
    as a diff for a changed block and whole for a missing one. The entry's
    `lines` are the item's lines that hold that text, the only ones its
    source quote may come from.'''
    text = world.docs.pages.get(f.page)
    now = None if text is None or f.kind == 'missing' else page_blocks(text).get(f.key)
    then = None if f.kind == 'new' else baselined_text(world.state, f.group, partial(snapshot_text, world.cache))(
        f.page, f.key_hash)
    release = world.state['groups'].get(f.group, {}).get('snapshot', {}).get(f.page)
    lines = [f'## {item} · {f.kind} · [{f.group}] {f.ref()}', '',
             f"Candidate sections: {', '.join(f.candidates)}", '']
    spans: list[list[int]] = []

    def show(label: str, body: str) -> None:
        lines.append(label)
        block = fenced(body)
        spans.append([len(lines) + 2, len(lines) + len(block) - 1])  # inside the fence
        lines.extend([*block, ''])

    if now is not None:
        show('Current text:', now)
    if f.kind == 'changed' and then is not None and now is not None:
        diff = difflib.unified_diff(then.split('\n'), now.split('\n'), f'the {release} snapshot', 'now', lineterm='')
        show(f'Diff against the {release} snapshot:', '\n'.join(diff))
    elif f.kind == 'missing' and then is not None:
        show(f'Baselined text, from the {release} snapshot (the block has left the page):', then)
    elif f.kind != 'new':
        lines += ['No cached snapshot holds its baselined text.', '']
    entry = {'item': item, 'group': f.group, 'kind': f.kind, 'ref': f.ref(), 'page': f.page,
             'key_hash': f.key_hash, 'candidates': f.candidates, 'lines': spans}
    return entry, lines


def block_items(world: World, found: list[Finding]) -> tuple[list[dict], list[str]]:
    '''The index entries and blocks.md for block findings, numbered B1, B2,
    ..., each entry's `lines` counted in blocks.md.'''
    entries, lines = [], ['# Block findings', '']
    for n, f in enumerate(found, start=1):
        entry, body = block_item(world, f'B{n}', f)
        entry['lines'] = [[first + len(lines), last + len(lines)] for first, last in entry['lines']]
        entries.append(entry)
        lines += body
    return entries, lines + ([] if found else ['None.', ''])


def release_items(world: World, labels: list[str], sids: list[str]) -> tuple[list[dict], list[str]]:
    '''The index entries and releases.md for untriaged releases: every bullet,
    numbered <release>#1, #2, ..., with the sections whose terms it contains
    as hints only (R6.6). Each release is untriaged for every one of `sids`,
    and hints and hits name only those.'''
    notes = release_notes(world.releases, set(labels), world.terms)
    entries, lines = [], ['# Untriaged releases', '']
    for label in labels:
        mine = list(sids)  # each release here is untriaged for every one of them
        bullets = [{'item': f'{label}#{n}', 'hints': [h for h in b['hints'] if h in mine], 'text': b['text']}
                   for n, b in enumerate(notes[label]['bullets'], start=1)]
        hits = [sid for sid in mine if any(sid in b['hints'] for b in bullets)]
        entries.append({'label': label, 'pending': mine, 'hits': hits, 'bullets': bullets})
        lines += [f'## {label}', '',
                  f"Untriaged for {len(mine)} section(s); term hits, as hints only: {', '.join(hits) or 'none'}.", '']
        lines += [f"- {b['item']} · hints: {', '.join(b['hints']) or 'none'} · {b['text']}" for b in bullets] + ['']
    return entries, lines + ([] if labels else ['None.', ''])


def triage(world: World, out: Path, through: str | None, size: int = RANGE, blocks: bool = False,
           replay: list[str] | None = None) -> Path | None:
    '''R8.4 step 1's packet: the guide and every bullet of each release after
    the triage cursor, each untriaged for every section. With `through`,
    only the untriaged releases up to that one. More than `size` of them
    need `through`: the error names the first range's, and each range's
    index names the next one's, the size-th untriaged release after its own.
    With `blocks`, each changed, missing or new block rides along too, less
    a block whose candidates are all reference only. Block findings belong
    to no release, so they ride in every range, the oldest first, and are
    settled there against the current docs. A missing page needs a manifest
    edit, so with `blocks` it is an owner item whose sections are held.
    None when nothing is due. With `replay`, the packet takes the named
    releases instead, oldest first, whatever the cursor, and its index says
    `replay`, so its settle prints no command: the ADVANCES recall replay
    (upkeep spec section 2).'''
    if replay:
        return replay_triage(world, out, through, blocks, replay)
    every = untriaged(world.state, world.releases)
    if through is not None and through not in every:
        raise SetupError(f"--through {through}: not an untriaged release ({', '.join(every) or 'none'})")
    if through is None and len(every) > size:
        raise SetupError(f"{len(every)} untriaged releases after {world.state['triaged']['release']}: take them in "
                         f'ranges of {size}, the first with --through {every[size - 1]}, or all at once with '
                         f'--through {every[-1]}')
    labels = every[:every.index(through) + 1] if through is not None else every
    after = every[len(labels):]
    reference_only = set(world.reference_only)
    pages = [f for f in world.findings if f.kind == 'missing-page'] if blocks else []
    found = [f for f in world.findings if f.kind in BLOCK_KINDS
             and not (f.candidates and set(f.candidates) <= reference_only)] if blocks else []
    held = page_holds(world) if blocks else set()
    if not labels and not found and not pages:
        return None
    return write_triage(world, out, labels, after[min(size, len(after)) - 1] if after else None, found, held,
                        [f'missing page {f.page} in group {f.group}: drop or remap it in manifest.toml' for f in pages],
                        replay=False)


def replay_triage(world: World, out: Path, through: str | None, blocks: bool, replay: list[str]) -> Path:
    '''triage's packet over the named releases, for the ADVANCES recall
    replay: releases only, each untriaged for every section, as a triage
    packet holds them.'''
    if through is not None:
        raise SetupError('--replay takes no --through')
    if blocks:
        raise SetupError('--replay takes no --blocks')
    known = {r.label for r in world.releases}
    unknown = [label for label in dict.fromkeys(replay) if label not in known]
    if unknown:
        raise SetupError(f"--replay {' '.join(unknown)}: not a release in the newest cached changelog")
    return write_triage(world, out, sorted(set(replay), key=version_key), None, [], set(), [], replay=True)


def write_triage(world: World, out: Path, labels: list[str], next_through: str | None, found: list[Finding],
                 held: set[str], owner: list[str], replay: bool) -> Path:
    '''A triage packet over the releases `labels`, oldest first, and the
    block findings `found`.'''
    order = list(world.state['sections'])
    rel_entries, rel_lines = release_items(world, labels, order)
    block_entries, block_lines = block_items(world, found)
    index = header(world, 'triage') | {
        'newest': labels[-1] if labels else None,
        'next_through': next_through,
        'quotes': {'guide': [GUIDE], 'source': [BLOCKS, RELEASES]},
        'groups': {gid: g.sections for gid, g in world.manifest.groups.items()},
        'blocks': block_entries,
        'releases': rel_entries,
        'held': sorted(held, key=order.index),
        'owner': owner,
        'reference_only': world.reference_only,
        'replay': replay,
    }
    return write_packet(world, out, index, {GUIDE: world.guide, BLOCKS: block_lines, RELEASES: rel_lines})


def group_docs(world: World, groups: list[str]) -> Path:
    '''R8.5's snapshot: the groups' cached pages copied, from the generation
    `load` pinned and not from a latest/ a check may since have swapped, to
    the head release's snapshot, which the verifier greps.'''
    pinned = Path(world.docs.origin)
    names = {page: page_file(page) for gid in groups for page in world.manifest.groups[gid].pages
             if (pinned / page_file(page)).is_file()}
    return copy_to_snapshot(world.cache, world.head, names, source=pinned)


def section_list(world: World, sids: list[str], notes: dict[str, list[str]]) -> tuple[dict, list[str]]:
    '''Each section's guide lines, then its notes: (sid -> [first, last],
    the sections.md lines).'''
    lines = section_lines(world.guide)
    out = ['# Sections', '']
    for sid in sids:
        out += [f'## {sid} · guide lines {lines[sid][0]}-{lines[sid][1]}', '', *notes.get(sid, []), '']
    return {sid: list(lines[sid]) for sid in sids}, out


def triage_notes(triaged: dict, sid: str) -> list[str]:
    '''The settled triage rows that sent a section to verify.'''
    rows = triaged.get('rows', {}).get(sid)
    return ['Triage rows that sent it here:', *(f'- {r}' for r in rows)] if rows else ['No triage row sent it here.']


def known_sections(world: World, ids: list[str]) -> None:
    unknown = [sid for sid in dict.fromkeys(ids) if sid not in world.state['sections']]
    if unknown:
        raise SetupError(f"unknown section IDs: {', '.join(unknown)}")


def read_settled(path: Path) -> dict:
    '''A settled triage's settled.json, as settle wrote it.'''
    if not path.is_file():
        raise SetupError(f'{path}: not found; run settle on the triage packet first')
    try:
        triaged = json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc:
        raise SetupError(f'{path}: not valid JSON ({exc}); settle the triage packet again') from None
    if not isinstance(triaged, dict) or triaged.get('mode') != 'triage':
        raise SetupError(f'{path}: not a settled triage')
    return triaged


def verify(world: World, out: Path, ids: list[str], settled: Path | None) -> list[Path]:
    '''R8.5's packets, one per group of the named sections: the guide, the
    sections' lines with the triage rows that sent them here, every block
    finding of the group, the changelog, and the group's pages copied to the
    head release's snapshot. From a settled triage, its `triaged_to` (as
    `advance_to`), `cleared` and `held` carry over for settle's bookkeeping,
    and no IDs means the sections it left pending; a section it cleared is
    refused, since it is not pending. With no IDs and no `--from`, the
    sections are the tracked ones pending for the move, `advance_to` is the
    head release (the move's target), and `nothing pending` refuses when
    there are none. Named IDs without `--from` keep `advance_to` empty, as a
    spot check never advances a section. `checked` names each section's checked
    release, so settle never advances one backwards. --out is checked before
    the snapshot is written.'''
    triaged = read_settled(settled) if settled else {}
    from_pending = not ids and not settled
    if from_pending:
        ids = [sid for sid in world.state['pending'] if sid not in world.reference_only]
        if not ids:
            raise SetupError(NOTHING_PENDING)
    ids = list(ids) or triaged.get('pending', [])
    if not ids:
        raise SetupError(f'{settled}: its triage left no section pending')
    known_sections(world, ids)
    again = [sid for sid in dict.fromkeys(ids) if sid in triaged.get('cleared', [])]
    if again:
        raise SetupError(f"{settled}: its triage cleared {', '.join(again)}, which it left out of the move's pending "
                         'sections; verify without --from')
    holds = page_holds(world) | set(triaged.get('held', []))
    owner = world.manifest.group_of()
    groups = [gid for gid in world.manifest.groups if any(owner[sid] == gid for sid in ids)]
    check_out(out, world.source.repo)
    docs = group_docs(world, groups)
    new_dir(out, world.source.repo)
    made = []
    for gid in groups:
        sids = [sid for sid in world.manifest.groups[gid].sections if sid in ids]
        found = [f for f in world.findings if f.group == gid and f.kind in BLOCK_KINDS]
        entries, block_lines = block_items(world, found)
        lines, section_md = section_list(world, sids, {sid: triage_notes(triaged, sid) for sid in sids})
        index = header(world, 'verify') | {
            'group': gid, 'sections': sids, 'lines': lines,
            'checked': {sid: world.state['sections'][sid]['checked']['release'] for sid in sids}, 'docs': str(docs),
            'advance_to': world.head if from_pending else triaged.get('triaged_to'), 'cleared': triaged.get('cleared', []),
            'held': [sid for sid in world.manifest.groups[gid].sections if sid in holds],
            'quotes': {'guide': [GUIDE], 'changelog': [CHANGELOG], 'docs': [str(docs)]}, 'blocks': entries,
        }
        made.append(write_packet(world, out / gid, index, {GUIDE: world.guide, SECTIONS: section_md,
                                                           BLOCKS: block_lines, CHANGELOG: world.docs.changelog}))
    return made


def audit(world: World, out: Path, group: str) -> Path:
    '''R8.6's packet: every section of the group, all its pages copied to the
    head release's snapshot, every bullet of each release after the lowest
    `checked` release among the group's sections (a reference-only section is
    re-verified only here), the changelog, and the group's block findings. --out is
    checked before the snapshot is written.'''
    if group not in world.manifest.groups:
        raise SetupError(f'unknown group {group}')
    sids = world.manifest.groups[group].sections
    check_out(out, world.source.repo)
    docs = group_docs(world, [group])
    low = min(version_key(world.state['sections'][sid]['checked']['release']) for sid in sids)
    labels = [r.label for r in reversed(world.releases) if version_key(r.label) > low]
    rel_entries, rel_lines = release_items(world, labels, sids)
    entries, block_lines = block_items(world, [f for f in world.findings if f.group == group and f.kind in BLOCK_KINDS])
    lines, section_md = section_list(world, sids, {})
    index = header(world, 'audit') | {
        'group': group, 'sections': sids, 'lines': lines, 'docs': str(docs), 'releases': rel_entries,
        'held': [sid for sid in sids if sid in page_holds(world)],
        'quotes': {'guide': [GUIDE], 'changelog': [CHANGELOG], 'docs': [str(docs)]}, 'blocks': entries,
    }
    return write_packet(world, out, index, {GUIDE: world.guide, SECTIONS: section_md, BLOCKS: block_lines,
                                            RELEASES: rel_lines, CHANGELOG: world.docs.changelog})


def change_mark(stamp: str, changed_release: str, changed: bool) -> str:
    '''The line a files packet puts above a cited section: unchanged, changed
    in a later release, or changed only by its text_hash.'''
    if not changed:
        return f'Unchanged since @{stamp}.'
    if version_key(changed_release) > version_key(stamp):
        return f'Changed after @{stamp}: now @{changed_release}.'
    return f'Changed after @{stamp}: its text differs from the text the file was cited against.'


def files(world: World, out: Path, paths: list[str]) -> list[Path]:
    '''R8.7's packets, one per file: a copy of the file, the guide, and its
    cited sections' lines and text, each marked when it changed after the
    file's stamp, by its changed release or by a text_hash that differs from
    the one `baseline cite` recorded (the lint's stale rule). No paths: the
    stale backlog. A path must be a citing file the lint reads, citing only
    sections both the baseline and the guide hold.'''
    citations, _ = read_citations(citing_files(world.source, world.manifest.guide))
    by_path = {c.path: c for c in citations}
    stale = dict(stale_citations(citations, world.state))
    targets = list(dict.fromkeys(paths)) or list(stale)
    unread = [path for path in targets if path not in by_path]
    if unread:
        raise SetupError(f"not a citing file the lint reads: {', '.join(unread)}")
    if not targets:
        raise SetupError('no stale citation: name the files to review')
    texts = {s.id: s.text for s in sections(world.guide) if s.id}
    for path in targets:
        lacking = [sid for sid in by_path[path].ids if sid not in world.state['sections'] or sid not in texts]
        if lacking:
            raise SetupError(f"{path}: cites section IDs the baseline or the guide lacks: {', '.join(lacking)}; "
                             'run lint')
    new_dir(out, world.source.repo)
    made = []
    for path in targets:
        c = by_path[path]
        changed = stale.get(path, [])
        marks = {sid: [change_mark(c.stamp, world.state['sections'][sid]['changed'], sid in changed), '',
                       *fenced(texts[sid])] for sid in c.ids}
        lines, section_md = section_list(world, list(c.ids), marks)
        copy = 'cited_' + path.rsplit('/', 1)[-1]
        folder = path.rpartition('/')[0] + '/'
        covered = {name: f'{COVERED}/{name.removeprefix(folder)}' for name in covered_files(world.source, path)}
        index = header(world, 'files') | {
            'file': path, 'copy': copy, 'stamp': c.stamp, 'sections': list(c.ids), 'lines': lines,
            'changed': changed, 'quotes': {'guide': [GUIDE]}, 'covered': covered,
        }
        contents = {GUIDE: world.guide, SECTIONS: section_md, copy: world.source.require(path)}
        contents |= {held: world.source.require(name) for name, held in covered.items()}
        made.append(write_packet(world, out / path.replace('/', '__'), index, contents))
    return made
