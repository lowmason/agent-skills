'''`baseline`: the only writer of baseline.json and of the guide's stamp
region, and of citation stamps (drift spec R7). These functions return new
state or text; cli.py writes it to the working tree, and nothing is
committed.'''
import copy
from pathlib import Path

from blocks import SEP, block_hash, cut_page, key_hash, key_names, page_blocks, select
from docs import is_platform, page_file, parse_llms, version_key
from guide import (NO_STAMP, anchor_problems, audited_order, checked_order, file_citation, held_sections,
                   reference_label, render_stamp, sections, stamp_bounds, text_hash, with_labels, with_stamp)
from state import ADVANCE_KEYS, FORMAT, Manifest, SetupError, Snapshot, block_namer, group_terms, no_snapshot, read_utf8

# R11.1: the July guide (verified at 2.1.219) and the refresh (at 2.1.288),
# both read at the guide's path before 79ad04f moved it.
OLD_GUIDE_PATH = 'specs/claude-code-customization-guide.md'
JULY = ('91474f6', '2.1.219')
REFRESH = ('c33bc99', '2.1.288')
# R11.1's map from heading to ID: plan 35's commit, the first guide with
# anchors. Its `##` and `###` headings are identical to the refresh's. Its path
# differs from OLD_GUIDE_PATH because 79ad04f moved the guide before 18b4a71.
ANCHORED = ('18b4a71', 'specs/guides/claude-code-customization-guide.md')


def next_changed(newest: str, citer_stamps) -> str:
    '''R2.4: the newest known release, unless that would not exceed the
    highest review stamp among the section's citers; then that stamp with a
    fourth component added or incremented.'''
    top = max(citer_stamps, key=version_key, default=None)
    if top is None or version_key(newest) > version_key(top):
        return newest
    parts = top.split('.')
    if len(parts) == 3:
        return top + '.1'
    return '.'.join(parts[:3] + [str(int(parts[3]) + 1)])


def derive_changed(july: str, refresh: str, current: str) -> dict[str, str]:
    '''R11.1: each section's `changed`. A section whose text is the same in
    the July guide and the refresh, aligned by (parent ##, heading) and
    compared with whitespace collapsed, keeps July's release; every other
    section takes the refresh's. The third input, `current`, is the guide at
    ANCHORED, so the result keys the 38 bootstrap IDs. Refusing a section the
    refresh lacks guards the ANCHORED constant.'''
    def by_key(text: str) -> dict:
        return {(s.parent, s.heading): ' '.join(s.text.split()) for s in sections(text)}
    old, new = by_key(july), by_key(refresh)
    out = {}
    for s in sections(current):
        key = (s.parent, s.heading)
        if key not in new:
            raise SetupError(f'R11.1: section {s.id} ({s.heading!r}) is not in the {REFRESH[0]} guide')
        out[s.id] = JULY[1] if old.get(key) == new[key] else REFRESH[1]
    return out


def check_ids(manifest: Manifest, guide_text: str) -> None:
    '''init and rebaseline need a guide whose anchors match the manifest.'''
    problems = anchor_problems(guide_text)
    anchors = {s.id for s in sections(guide_text) if s.id}
    problems += [f'section {sid} is in manifest.toml but not the guide'
                 for sid in sorted(set(manifest.group_of()) - anchors)]
    problems += [f'section {sid} is in the guide but not manifest.toml'
                 for sid in sorted(anchors - set(manifest.group_of()))]
    if problems:
        raise SetupError('\n'.join(problems))


def select_blocks(text: str, mark: str, terms: set[str]) -> dict[str, str]:
    '''One page's selected blocks as baseline.json stores them, key hash ->
    block hash, in page order (R2.3).'''
    found = page_blocks(text)
    return {key_hash(k): block_hash(found[k]) for k in select(found, mark, terms)}


def init(manifest: Manifest, guide_text: str, docs: Path, release: str, day: str,
         changed: dict[str, str]) -> dict:
    '''R2.6: the initial baseline, from a snapshot directory and never from
    live docs. A mapped page the snapshot lacks stays unbaselined, so its
    selected blocks report as new. A section that `changed` lacks was created
    after the bootstrap and takes `release`, since init baselines every
    section's text at `release` (spec S4, designer's call 7).'''
    check_ids(manifest, guide_text)
    terms = group_terms(manifest, guide_text)
    llms = docs / 'llms.txt'
    stamp = {'release': release, 'date': day}
    state: dict = {'format': FORMAT, 'reference': dict(stamp), 'triaged': dict(stamp), 'pending': [], 'advances': [],
                   'sections': {}, 'groups': {},
                   'llms': sorted(parse_llms(read_utf8(llms))) if llms.is_file() else [], 'cited': {}}
    for s in sections(guide_text):
        state['sections'][s.id] = {'checked': {'release': release, 'date': day},
                                   'changed': changed.get(s.id, release),
                                   'audited': {'release': release, 'date': day},
                                   'text_hash': text_hash(s.text)}
    for gid, group in manifest.groups.items():
        watched = set().union(*terms[gid].values())
        blocks, snapshot = {}, {}
        for page, mark in group.pages.items():
            path = docs / page_file(page)
            if path.is_file():
                blocks[page] = select_blocks(read_utf8(path), mark, watched)
                snapshot[page] = release
        state['groups'][gid] = {'blocks': blocks, 'snapshot': snapshot}
    return state


def upgrade(raw: dict) -> dict:
    '''A format-3 baseline as format 4 (upkeep spec section 1): the reference
    release is the lowest `checked` stamp and the triage cursor the highest,
    in checked_order. A section checked below the cursor is pending for the
    move, in section order. A new dict; `raw` stays as it was.'''
    stamps = {sid: s['checked'] for sid, s in raw['sections'].items()}
    low, high = min(stamps.values(), key=checked_order), max(stamps.values(), key=checked_order)
    head = {'format': FORMAT, 'reference': dict(low), 'triaged': dict(high),
            'pending': [sid for sid, stamp in stamps.items() if version_key(stamp['release']) < version_key(high['release'])],
            'advances': []}
    return {**head, **{k: copy.deepcopy(v) for k, v in raw.items() if k != 'format'}}


def known(state: dict, ids) -> None:
    unknown = [sid for sid in dict.fromkeys(ids) if sid not in state['sections']]
    if unknown:
        names = ', '.join(unknown)
        raise SetupError(f'unknown section IDs: {names}')


def check_forward(state: dict, ids, to: str) -> None:
    '''advance and audited never move a section's `checked` backwards.'''
    behind = [sid for sid in dict.fromkeys(ids) if version_key(to) < version_key(state['sections'][sid]['checked']['release'])]
    if behind:
        names = ', '.join(behind)
        raise SetupError(f'{to} is older than the checked release of {names}')


def accept(state: dict, guide_text: str, ids, substantive: bool, newest: str | None,
           citer_stamps: dict[str, list[str]] | None = None) -> dict:
    '''R7 accept: record each section's current text_hash. Substantive also
    sets a new `changed` (R2.4), which flags the section's citers; only it
    reads `newest`, which an editorial accept may leave None, and
    `citer_stamps`, each section's citers' review stamps. Editorial moves
    each `cited` hash that matched the old text_hash to the new one, so it
    flags no citer (R2.4).'''
    known(state, ids)
    by_id = {s.id: s for s in sections(guide_text) if s.id}
    absent = ', '.join(sid for sid in dict.fromkeys(ids) if sid not in by_id)
    if absent:
        raise SetupError(f'section IDs not in the guide: {absent}')
    new = copy.deepcopy(state)
    for sid in ids:
        old, current = state['sections'][sid]['text_hash'], text_hash(by_id[sid].text)
        new['sections'][sid]['text_hash'] = current
        if substantive:
            new['sections'][sid]['changed'] = next_changed(newest, (citer_stamps or {}).get(sid, []))
            continue
        for hashes in new['cited'].values():
            if hashes.get(sid) == old:
                hashes[sid] = current
    return new


def check_add_ids(state: dict, manifest: Manifest, guide_text: str, ids) -> None:
    '''R7 add's three ID refusals, in this order: an ID that is no guide
    anchor, an ID in no manifest.toml group, an ID that baseline.json already
    holds. The first check that fails raises with every ID that fails it, each
    once, in argument order. cli.py runs it before it reads the cache or the
    citations, so these refusals come first. Each ID is judged on its own, so
    an unrelated half-edited section does not refuse add.'''
    ids = list(dict.fromkeys(ids))
    anchors = {s.id for s in sections(guide_text) if s.id}
    group_of = manifest.group_of()
    for refusal, failed in (('not a guide anchor', lambda sid: sid not in anchors),
                            ('in no manifest.toml group', lambda sid: sid not in group_of),
                            ('already in baseline.json', lambda sid: sid in state['sections'])):
        names = ', '.join(sid for sid in ids if failed(sid))
        if names:
            raise SetupError(f'baseline add: {refusal}: {names}')


def add(state: dict, manifest: Manifest, guide_text: str, ids, newest: str,
        citer_stamps: dict[str, list[str]]) -> dict:
    '''R7 add (D1, D4): the entry of each section created after init, once the
    guide anchors it and a manifest.toml group lists it, after check_add_ids's
    refusals. `text_hash` is its current text. `checked` and `audited` copy
    the oldest among the group's stored sections, in the stamp's own orders,
    or among every stored section when the group has none, so add claims no
    check or audit and never moves the stamp. `changed` follows R2.4 over
    `citer_stamps`, each section's citers' review stamps. Every ID reads
    `state` as it was before the run. `sections` follows the guide's heading
    order, then the stored IDs the guide lacks, which wait for `drop`.'''
    check_add_ids(state, manifest, guide_text, ids)
    ids = list(dict.fromkeys(ids))
    by_id = {s.id: s for s in sections(guide_text) if s.id}
    group_of = manifest.group_of()
    stored = state['sections']
    entries = {}
    for sid in ids:
        peers = [stored[p] for p in manifest.groups[group_of[sid]].sections if p in stored] or list(stored.values())
        entries[sid] = {'checked': dict(min((p['checked'] for p in peers), key=checked_order)),
                        'changed': next_changed(newest, citer_stamps.get(sid, [])),
                        'audited': dict(min((p['audited'] for p in peers), key=audited_order)),
                        'text_hash': text_hash(by_id[sid].text)}
    new = copy.deepcopy(state)
    merged = {**new['sections'], **entries}
    order = [s.id for s in sections(guide_text) if s.id in merged]
    order += [sid for sid in stored if sid not in order]
    new['sections'] = {sid: merged[sid] for sid in order}
    return new


def drop(state: dict, manifest: Manifest, guide_text: str, ids) -> dict:
    '''R7 drop (designer's calls 6 and 9): the mirror of add. It removes each
    ID's `sections` entry and the ID from every map in `cited`, once the guide
    no longer anchors it and no manifest.toml group lists it. A file whose map
    empties leaves `cited`. `groups`, `llms` and `format` stay, so a group
    that has left the manifest keeps its `groups` entry: only rehash reads one,
    and it handles one already. It refuses in this order, and the first check
    that fails raises with every ID that fails it, each once, in argument
    order: an ID that is still a guide anchor, an ID still in a group, an ID
    that baseline.json lacks (`known`), then a run that would leave `sections`
    empty. Each ID is judged on its own, so an unrelated half-edited section
    does not refuse drop.'''
    ids = list(dict.fromkeys(ids))
    anchors = {s.id for s in sections(guide_text) if s.id}
    group_of = manifest.group_of()
    for refusal, failed in (('still a guide anchor', lambda sid: sid in anchors),
                            ('still in a manifest.toml group', lambda sid: sid in group_of)):
        names = ', '.join(sid for sid in ids if failed(sid))
        if names:
            raise SetupError(f'baseline drop: {refusal}: {names}')
    known(state, ids)
    if not set(state['sections']) - set(ids):
        raise SetupError('baseline drop: would leave baseline.json with no section')
    new = copy.deepcopy(state)
    for sid in ids:
        del new['sections'][sid]
    kept = {path: {sid: h for sid, h in by_id.items() if sid not in ids} for path, by_id in new['cited'].items()}
    new['cited'] = {path: by_id for path, by_id in kept.items() if by_id}
    return new


def record_cites(state: dict, ids_by_path: dict[str, tuple[str, ...]], present: set[str]) -> dict:
    '''R7 cite's record: each path in `ids_by_path` maps to its cited
    sections' current text_hash, IDs sorted. A `cited` path not in
    `present`, the files the citation scan finds, is dropped. Paths stay
    sorted, so branches that cite different files edit different lines.'''
    new = copy.deepcopy(state)
    cited = {path: by_id for path, by_id in new['cited'].items() if path in present}
    for path, ids in ids_by_path.items():
        cited[path] = {sid: state['sections'][sid]['text_hash'] for sid in sorted(set(ids))}
    new['cited'] = {path: cited[path] for path in sorted(cited)}
    return new


def advance(state: dict, ids, to: str, labels: set[str], day: str) -> dict:
    '''R7 advance: set `checked` to a changelog release, dated the day of the
    check. It never moves a section backwards.'''
    known(state, ids)
    if to not in labels:
        raise SetupError(f'{to} is not a release in the newest cached changelog')
    check_forward(state, ids, to)
    new = copy.deepcopy(state)
    for sid in ids:
        new['sections'][sid]['checked'] = {'release': to, 'date': day}
    return new


def triaged(state: dict, settled: dict, labels: set[str], day: str) -> dict:
    '''A settled triage's record (upkeep spec section 2): move the triage
    cursor to its `triaged_to`, dated the day of the triage, and add its
    pending sections and the `advances` it does not hold yet, one per (item,
    artifact). A `triaged_to` of None keeps the cursor. It never moves the
    cursor backwards and never touches a section's `checked`.'''
    ids = settled.get('pending', [])
    known(state, ids)
    to = settled.get('triaged_to')
    new = copy.deepcopy(state)
    if to is not None:
        if to not in labels:
            raise SetupError(f'{to} is not a release in the newest cached changelog')
        cursor = state['triaged']['release']
        if version_key(to) < version_key(cursor):
            raise SetupError(f'{to} is older than the triage cursor {cursor}')
        new['triaged'] = {'release': to, 'date': day}
    new['pending'] = [*state['pending'], *(sid for sid in state['sections']
                                           if sid in ids and sid not in state['pending'])]
    held = {(a['item'], a['artifact']) for a in new['advances']}
    for a in settled.get('advances', []):
        if (a['item'], a['artifact']) not in held:
            held.add((a['item'], a['artifact']))
            new['advances'].append({key: a[key] for key in ADVANCE_KEYS})
    return new


def move(state: dict, reference_only: list[str], to: str, labels: set[str], day: str, hold: list[str]) -> dict:
    '''Close a move (upkeep spec section 4, step 8): set the reference release
    to `to`, dated `day`, and advance `checked` to it for each tracked section
    that is not pending, not held and checked below it. A held or pending
    section keeps its older `checked`, and stays pending while it is below
    `to`, or when it is named in `hold`. The move never waits for a held
    section, so the 30-day cap clears at every move. `to` is a release in the
    newest cached changelog, no older than the reference release and no newer
    than the triage cursor. The `advances` for releases up to `to` are cleared, and the newer ones stay.'''
    known(state, hold)
    if to not in labels:
        raise SetupError(f'{to} is not a release in the newest cached changelog')
    reference = state['reference']['release']
    if version_key(to) < version_key(reference):
        raise SetupError(f'{to} is older than the reference release {reference}')
    if version_key(to) > version_key(state['triaged']['release']):
        raise SetupError(f'triage through {to} first')
    untracked = [sid for sid in dict.fromkeys(hold) if sid in reference_only]
    if untracked:
        raise SetupError(f"{', '.join(untracked)} is reference only, so a move cannot hold it")
    new = copy.deepcopy(state)
    stamp = {'release': to, 'date': day}
    for sid, section in new['sections'].items():
        below = version_key(section['checked']['release']) < version_key(to)
        if below and sid not in reference_only and sid not in state['pending'] and sid not in hold:
            section['checked'] = dict(stamp)
    new['reference'] = dict(stamp)
    new['pending'] = [sid for sid, section in new['sections'].items()
                      if sid in hold or (sid in state['pending'] and version_key(section['checked']['release']) < version_key(to))]
    new['advances'] = [a for a in state['advances'] if version_key(a['release']) > version_key(to)]
    return new


def audited(state: dict, manifest: Manifest, group: str, release: str, day: str) -> dict:
    '''R7 audited: set `audited` for the group's sections to the current
    release and day, and advance their `checked` to it, never backwards.'''
    if group not in manifest.groups:
        raise SetupError(f'unknown group {group}')
    ids = manifest.groups[group].sections
    known(state, ids)
    check_forward(state, ids, release)
    new = copy.deepcopy(state)
    for sid in ids:
        new['sections'][sid]['audited'] = {'release': release, 'date': day}
        new['sections'][sid]['checked'] = {'release': release, 'date': day}
    return new


def _drop(g: dict, page: str, keys: set[str] | None, group: str) -> str:
    '''Drop baselined blocks of a page the group no longer maps: all of them
    with the page's snapshot, or only the listed keys. Returns the note.'''
    if keys is None:
        g['blocks'].pop(page)
        g['snapshot'].pop(page, None)
        return f'{page}: no longer mapped to {group}; dropped its baselined blocks'
    for key in keys:
        g['blocks'][page].pop(key, None)
    return f'{page}: no longer mapped to {group}; dropped the listed blocks'


def rebaseline(state: dict, manifest: Manifest, guide_text: str, group: str, refs: list[str],
               latest: Path, release: str, snapshot: Snapshot = no_snapshot) -> tuple[dict, list[str], list[str]]:
    '''R7 rebaseline: re-hash the group's selected blocks from latest/, all of
    them or the listed refs: `<page>`, or `<page> › <key>` as check prints a
    block, a key hash for a block check could not name. A listed key that is
    no longer selected leaves the baseline. A listed run refuses when an
    unlisted baselined block on the page also changed or is gone, since the
    page's snapshot would then not hold its baselined text; the refusal names
    a gone block from `snapshot`, as check does. Returns the new state, the pages to
    snapshot to <release>/docs, and notes.

    A missing page keeps its entries: it needs a manifest edit, not a
    rebaseline. A full run also drops the pages the group no longer maps.
    Every run refreshes the llms.txt slug list.'''
    if group not in manifest.groups:
        raise SetupError(f'unknown group {group}')
    check_ids(manifest, guide_text)
    llms_path = latest / 'llms.txt'
    if not llms_path.is_file():
        raise SetupError(f'{llms_path}: no latest fetch; run check first')
    slugs = parse_llms(read_utf8(llms_path))
    mapped = manifest.groups[group].pages
    watched = set().union(*group_terms(manifest, guide_text)[group].values())
    stored = state['groups'].get(group, {}).get('blocks', {})
    targets: dict[str, set[str] | None] = {}
    for ref in refs or list(mapped):
        page, sep, key = ref.partition(SEP)
        if not sep:
            targets[page] = None
        elif targets.get(page, set()) is not None:
            targets.setdefault(page, set()).add(key if key in stored.get(page, {}) else key_hash(key))
    name = block_namer(state, group, snapshot)
    new = copy.deepcopy(state)
    g = new['groups'].setdefault(group, {'blocks': {}, 'snapshot': {}})
    snap, notes = [], []
    for page, keys in targets.items():
        if page not in mapped:
            if page not in g['blocks']:
                raise SetupError(f'{page} is neither mapped to nor baselined in {group}')
            notes.append(_drop(g, page, keys, group))
            continue
        path = latest / page_file(page)
        if not path.is_file() or (not is_platform(page) and page not in slugs):
            notes.append(f'{page}: missing page; kept its entries. Drop or remap it in manifest.toml first')
            continue
        text = read_utf8(path)
        chosen = select_blocks(text, mapped[page], watched)
        if keys is None:
            g['blocks'][page] = chosen
        else:
            found = page_blocks(text)
            live = key_names(found)
            hashes = {key_hash(k): block_hash(t) for k, t in found.items()}
            moved = [page + SEP + (live[k] if k in live else name(page, k)) for k, h in g['blocks'].get(page, {}).items()
                     if k not in keys and hashes.get(k) != h]
            if moved:
                listed = ', '.join(moved)
                raise SetupError(f'{page}: also changed or gone since the baseline: {listed};'
                                 ' list them too, or rebaseline the whole page')
            merged = {**g['blocks'].get(page, {})}
            for key in keys:
                if key in chosen:
                    merged[key] = chosen[key]
                else:
                    merged.pop(key, None)
            order = list(chosen) + [k for k in merged if k not in chosen]
            g['blocks'][page] = {k: merged[k] for k in order if k in merged}
        g['snapshot'][page] = release
        snap.append(page)
    if not refs:
        for page in [p for p in g['blocks'] if p not in mapped]:
            notes.append(_drop(g, page, None, group))
    new['llms'] = sorted(slugs)
    return new, snap, notes


def rehash_page(stored: dict[str, str], text: str, mark: str | None, watched: set[str],
                where: str) -> tuple[dict, int, int]:
    '''One page's baselined blocks re-derived from its snapshot text under
    R3.2's MDX rewrite: the new entries, how many joined and how many left.
    `where` names the page and its snapshot in the refusal.'''
    raw = cut_page(text, rewrite_mdx=False)
    rewritten = cut_page(text)
    raw_hashes = {key_hash(b.key): block_hash(b.text) for b in raw}
    hashes = {key_hash(b.key): block_hash(b.text) for b in rewritten}
    stale = [kh for kh, h in stored.items() if h not in (raw_hashes.get(kh), hashes.get(kh))]
    if stale:
        raise SetupError(f'{where}: {len(stale)} baselined block(s) match neither parse of the snapshot;'
                         ' rebaseline the page instead')
    holder = {i: key_hash(b.key) for b in raw for i in b.lines}
    chosen = set(select({b.key: b.text for b in rewritten}, mark, watched)) if mark else set()
    out = {}
    for b in rewritten:
        kh = key_hash(b.key)
        cut_here = kh not in raw_hashes and b.key in chosen and holder.get(b.lines[0]) in stored
        if kh in stored or cut_here:
            out[kh] = hashes[kh]
    return out, sum(1 for kh in out if kh not in stored), sum(1 for kh in stored if kh not in out)


def rehash(state: dict, manifest: Manifest, guide_text: str, snapshot: Snapshot) -> tuple[dict, list[str]]:
    '''R7 rehash (owner, 2026-10-20): re-derive every group's baselined
    blocks from each page's own snapshot under R3.2's MDX rewrite, so a
    baseline the parser before it wrote compares with the rewritten pages.
    A block whose key both parses give keeps its membership. A block cut at a
    rewritten heading joins when it is selected now and the old block that
    held its first line was baselined; a key only the old parse gave leaves.
    Snapshots and every other field stay. A second run changes nothing.
    Refuses a page without its snapshot, and a stored hash that neither parse
    of the snapshot gives. Returns the new state and a note per page whose
    keys changed.'''
    check_ids(manifest, guide_text)
    terms = group_terms(manifest, guide_text)
    new = copy.deepcopy(state)
    notes = []
    for gid, g in new['groups'].items():
        mapped = manifest.groups[gid].pages if gid in manifest.groups else {}
        watched = set().union(*terms.get(gid, {}).values())
        for page, stored in g['blocks'].items():
            release = g['snapshot'].get(page)
            text = None if release is None else snapshot(page, release)
            if text is None:
                raise SetupError(f'{page} in {gid}: no {release} snapshot to re-derive its blocks from')
            g['blocks'][page], joined, left = rehash_page(stored, text, mapped.get(page), watched,
                                                          f'{page} in {gid} ({release} snapshot)')
            if joined or left:
                notes.append(f'{page} in {gid}: {joined} block(s) added at rewritten headings,'
                             f' {left} block(s) gone after the rewrite')
    return new, notes


def stamp(guide_text: str, state: dict, reference_only: list[str]) -> str:
    '''R7 stamp: the guide with its stamp region regenerated (R1.2) and each
    reference-only section's label written from its `checked` stamp.'''
    if stamp_bounds(guide_text) is None:
        raise SetupError(f'guide: {NO_STAMP}')
    labels = {sid: reference_label(state['sections'][sid]['checked'])
              for sid in reference_only if sid in state['sections']}
    stamped = with_stamp(guide_text, render_stamp(state, held_sections(state, reference_only)))
    return with_labels(stamped, labels)


def cite(path: str, text: str, state: dict) -> tuple[str, str]:
    '''R7 cite: the file's text with its citation stamped at the highest
    `changed` among its cited sections, and that stamp. A file without one
    well-formed, well-placed citation, or citing a section baseline.json
    lacks, is a SetupError (R6.9: exit 2).'''
    citation, problems = file_citation(path, text)
    if problems:
        raise SetupError('\n'.join(problems))
    if citation is None:
        raise SetupError(f'{path}: carries no citation')
    try:
        known(state, citation.ids)
    except SetupError as exc:
        raise SetupError(f'{path}: {exc}') from None
    stamp = max((state['sections'][sid]['changed'] for sid in citation.ids), key=version_key)
    lines = text.split('\n')
    lines[citation.line - 1] = lines[citation.line - 1].replace(f'@{citation.stamp}', f'@{stamp}')
    return '\n'.join(lines), stamp
