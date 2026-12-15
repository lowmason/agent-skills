'''`settle`: the deterministic half of a /cc-guide run (drift spec R8.4
steps 4-6, R8.8 steps 1-4, R8.10). It reads a packet's index.json beside
the verifier's report.md, parses the report's rows, re-greps every quote
(quotes.py), and prints what follows. It writes nothing but a settled
triage's settled.json in the packet; `baseline` records the outcome. Each
rebaseline it prints ends with --head and the packet's head, so `baseline`
refuses it once a later fetch has moved latest/.

- triage fails safe: a block the report leaves out, a release with no
  coverage line and a row whose quote fails all become UNSURE, handled as
  TOUCHES, and a block row's failed quote takes every candidate of its
  block with it. A source quote counts only within its own item's text. A
  line that does not parse still flags each section it names and each
  candidate of a block it names, and sends a bullet it names to its hints;
  one whose first field names a release, however it marks the label up, is
  a coverage line and leaves each release it names uncovered, and a row
  that does not parse and names no section, block or bullet sends every
  section in the packet. A flagged section is pending for the move, or,
  when it is reference only, waits for its audit; nothing goes to verify
  and no section advances. It prints the rebaseline commands, then the
  `baseline triaged` command that moves the triage cursor and records the
  pending sections; a group's blocks wait while a section a row for one of
  them flagged, in any group, is flagged. An owner item stops the cursor
  below its release. An ADVANCES row is kept, for `baseline triaged` to
  store, when its item is a bullet in the packet, its source quote is in
  that bullet's text and its artifact is a tracked file; any other is
  listed as unverified and holds nothing. A replay packet's settle prints
  the same lines but no command, and writes no settled.json.
- verify, audit and files discard a row whose quote fails, a quote a row
  need not give included, and list it as unverified. Surviving corrections
  are listed to apply; JUDGMENT, NOT FOUND, omissions and not-covered rows
  are the owner's call. Each section in scope, or each cited section in
  files, needs a surviving row or a `<section> | none` line. A section is
  held, neither advanced nor audited, when it is left out, when a discarded
  row would have changed it, when a correction to it is left for the owner,
  when its triage held it, or when `--hold` names it; a file is held, not
  cited, the same way, and when the file in the checkout settle runs from
  no longer matches the packet's copy, which the verifier read, apart from
  its citation's stamp, the one thing `baseline cite` rewrites: a changed
  list of cited sections holds it too. So settle a files report before
  fixing a contradiction it lists, and run the cite it printed then: a
  settle after the fix holds the file. A row outside the packet's sections
  holds nothing: the run neither reviews nor advances that section, and its
  triage may have advanced it already. A row whose guide line is in no
  section, past the guide's last line included, or whose range of lines
  (`L<first>-<last>`) spans two sections, holds every section in the
  packet. A `<section> | none` line with more words after `none` is listed
  as unparseable and answers nothing, but holds nothing by itself (owner
  ruling, 2026-12-10). A hold keeps `accept`, for the text the run changed.

report_grammar.py states how a report's lines split into rows, and which
lines are no rows. Settle also drops, without listing it, a well-formed
`<section> | none` line in verify and audit for a section outside the
packet. Any other line holding `|` that is no row is listed as
unparseable.
'''
import json
import re
import shlex
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

from blocks import fenced_lines
from docs import LABEL_RE, version_key
from guide import CITE_SHAPED_RE, STAMP_PATTERN, sections
from lint import CLI
from packets import BLOCKS, GUIDE, INDEX, REPORT, SETTLED, section_lines
from quotes import QuoteFiles
from report_grammar import (ADVANCES, ADVANCES_QUOTES, CHANGELOG_REF_RE, DOC_REF_RE, FILE_REF_RE, FILES_QUOTES,
                            LINE_REF_RE, LIST_ITEM_RE, TRIAGE_QUOTES, VERIFY_QUOTES, given, none_line, none_with_words,
                            report_lines, split_row, unquote)
from state import SetupError, Source, covered_files, default_cache, read_utf8

# The checkout this file sits in, as cli.py's REPO: the one whose files `baseline cite` stamps.
REPO = Path(__file__).resolve().parents[2]
TRIAGE_VERDICTS = ('TOUCHES', 'NOISE', 'UNSURE')
CORRECTIONS = ('STALE', 'WRONG', 'PARTIAL')
MECHANISM = 'JUDGMENT (mechanism STALE)'
VERIFY_VERDICTS = ('CONFIRMED', *CORRECTIONS, 'NOT FOUND', 'JUDGMENT', MECHANISM)
FILES_VERDICTS = ('consistent', 'contradicts', 'not covered')
TODO = 'TODO(owner)'
# A line that opens a Markdown block of its own ends a list item's lazy continuation.
BLOCK_START_RE = re.compile(r'[ \t]*(?:[-*+][ \t]|\d+[.)][ \t]|#{1,6}[ \t]|```|~~~|>|<)')
# A broken triage line's words that may name a section, a block, a bullet (`2.1.297#3`, never its release) or a release.
NAME_RE = re.compile(r'[\w.#-]+')
LEFT_OUT = 'left out (no surviving row, no none line)'


class Packet(NamedTuple):
    folder: Path
    index: dict
    report: str
    guide: str
    ids: list[str]  # the guide's section IDs, in guide order
    spans: dict[str, tuple[int, int]]  # each section's guide lines, 1-based, never past the guide's last line


def read_packet(folder: Path) -> Packet:
    '''A packet's index, its guide copy and the verifier's report.md.'''
    for name in (INDEX, GUIDE, REPORT):
        if not (folder / name).is_file():
            raise SetupError(f'{folder / name}: not found; save the verifier\'s report as {REPORT} in the packet'
                             if name == REPORT else f'{folder / name}: not found; not a packet')
    index = json.loads((folder / INDEX).read_text(encoding='utf-8'))
    guide = (folder / GUIDE).read_text(encoding='utf-8')
    last = len(guide.splitlines())
    spans = {sid: (first, min(end, last)) for sid, (first, end) in section_lines(guide).items()}
    return Packet(folder, index, (folder / REPORT).read_text(encoding='utf-8'), guide,
                  [s.id for s in sections(guide) if s.id], spans)


def command(p: Packet, *words: str) -> str:
    '''A cli.py command for the packet. One built on a cache other than the
    default names it, as the root option --cache, before the subcommand.'''
    cache = p.index.get('cache')
    root = ('--cache', cache) if cache and Path(cache).resolve() != default_cache().resolve() else ()
    return CLI + ' ' + ' '.join(shlex.quote(w) for w in (*root, *words))


CONFORMANCE = 'uv run --with pyyaml python build/check_conformance.py'


class Settled(NamedTuple):
    lines: list[str]   # what settle prints
    clean: bool        # every row parsed and every quote was found, nothing discarded or left out
    saved: dict | None  # settled.json, for a triage


# ---- triage (R8.4 steps 4-6) ----------------------------------------------

class Tally:
    '''A triage report read row by row: the sections each item sends to
    verify, why, and what the report got wrong or left out.'''

    def __init__(self, p: Packet, repo: Path):
        self.p = p
        self.source = Source(repo)
        self.files = QuoteFiles(p.folder)
        self.blocks = {b['item']: b for b in p.index['blocks']}
        self.releases = {r['label']: r for r in p.index['releases']}
        self.bullets = {b['item']: b for r in p.index['releases'] for b in r['bullets']}
        self.release_of = {b['item']: r['label'] for r in p.index['releases'] for b in r['bullets']}
        self.flags: dict[str, list[str]] = {}     # section -> why it goes to verify, as settle prints it
        self.evidence: dict[str, list[str]] = {}  # section -> the same, with each row and item, for the verify packet
        # (release or None, text): an owner item with a release caps the advance below it
        self.owner: list[tuple[str | None, str]] = [(None, o) for o in p.index['owner']]
        self.notes: list[str] = []
        self.answered: set[str] = set()
        self.covered: dict[str, list[str]] = {}
        self.failed = self.unparseable = 0
        # The sections in the packet: every block's candidates and every section a release is untriaged for.
        within = {sid for b in p.index['blocks'] for sid in b['candidates']} | {
            sid for r in p.index['releases'] for sid in r['pending']}
        self.scope = [sid for sid in p.ids if sid in within]
        self.by_block: dict[str, set[str]] = {}  # block item -> the sections its rows flagged, in any group
        self.broken_blocks: list[tuple[str, str, str]] = []  # (block, why, detail): a broken line names the block
        self.spoiled: set[str] = set()  # releases a broken line names, never covered
        self.stray: list[str] = []  # broken rows that name no section, block or bullet
        self.advances: dict[tuple[str, str], dict] = {}  # (item, artifact) -> a kept ADVANCES row, the first given
        self.unverified: list[str] = []  # ADVANCES rows settle could not keep; they hold nothing

    def named(self, item: str) -> str:
        if item in self.blocks:
            return f"{item}, block {self.blocks[item]['ref']}"
        return f"{item}, bullet \"{self.bullets[item]['text']}\""

    def flag(self, sid: str, why: str, detail: str, item: str | None = None) -> None:
        self.flags.setdefault(sid, []).append(why)
        self.evidence.setdefault(sid, []).append(detail)
        if item in self.blocks:
            self.by_block.setdefault(item, set()).add(sid)

    def candidates(self, item: str, why: str, detail: str) -> None:
        '''Every candidate of a block whose row fails safe goes to verify.'''
        for sid in self.blocks[item]['candidates']:
            self.flag(sid, why, detail, item)

    def broken(self, line: str, kind: str) -> None:
        '''A line that does not parse is listed, and still fails safe on what
        it names: each section goes to verify; each block's candidates do too
        once a row answers that block (one with no row goes as `no row`); a
        bullet falls back to its hints. A line whose first field names a
        release is a coverage line, however it marks the label up, and every
        release it names stays uncovered; a release a broken row mentions only
        after its first field does not. A row that names no section, block or
        bullet holds the whole packet.'''
        self.notes.append(f'unparseable {kind}: {line}')
        self.unparseable += 1
        names = {name.rstrip('.') for name in NAME_RE.findall(line)}
        first = (split_row(line, 2) or [''])[0]
        sids = [sid for sid in self.p.ids if sid in names]
        blocks = [item for item in self.blocks if item in names]
        bullets = [item for item in self.bullets if item in names]
        lead = {name.rstrip('.') for name in NAME_RE.findall(first)}
        coverage = any(label in lead for label in self.releases)
        releases = [label for label in self.releases if label in names] if coverage else []
        if not (sids or blocks or bullets or releases):
            self.stray.append(line)
            return
        known = first in self.blocks or first in self.bullets or first in self.releases
        why = f'{first}: its {kind} does not parse' if known else f'a {kind} that does not parse names it'
        for sid in sids:
            self.flag(sid, why, f'{why}: {line}')
        for item in blocks:
            self.by_block.setdefault(item, set()).update(sids)
            said = why if item == first else f'{item}: a {kind} that does not parse names it'
            self.broken_blocks.append((item, said, f'{said}: {line}'))
        for item in bullets:
            self.fallback(item, 'its row does not parse' if item == first else f'a {kind} that does not parse '
                          'names it', line)
        self.spoiled.update(releases)

    def fallback(self, item: str, why: str, line: str) -> None:
        '''A bullet whose row says nothing safe goes to verify for each
        section its terms hint at, or is an owner item when they hit none.'''
        hints = self.bullets[item]['hints']
        for hint in hints:
            self.flag(hint, f'{item}: {why}', f'{self.named(item)}: {why}: {line}')
        if not hints:
            self.owner.append((self.release_of[item], f"{item}: {why}, and its bullet hits no section's terms"))

    def source_found(self, item: str, quote: str) -> bool:
        '''A source quote counts only within its own item: a block's text in
        blocks.md, by the lines its index entry names, or a bullet's text.'''
        if not quote:
            return False
        if item in self.bullets:
            return quote in self.bullets[item]['text']
        lines = self.files.lines(BLOCKS) or []
        return any(quote in lines[n - 1] for first, last in self.blocks[item]['lines']
                   for n in range(first, min(last, len(lines)) + 1))

    def advances_row(self, line: str) -> None:
        '''An ADVANCES row is kept when its item is a bullet in the packet,
        its source quote is in that bullet's text, its why is given and its
        artifact is one tracked file. Any other is listed as unverified and
        holds nothing: it flags no section, names no owner item and leaves
        its release's coverage as it is.'''
        row = split_row(line, 5, ADVANCES_QUOTES)
        item, artifact = (row[1], given(row[2])) if row else ('', '')
        if not (row is not None and item in self.bullets and given(row[4])
                and self.source_found(item, unquote(row[3])) and artifact and self.tracked(artifact)):
            self.unverified.append(line)
            return
        self.advances.setdefault((item, artifact), {'release': self.release_of[item], 'item': item,
                                                    'artifact': artifact, 'line': given(row[4])})

    def tracked(self, artifact: str) -> bool:
        '''Whether the artifact path is one tracked file in the checkout. A
        path git refuses, as one outside the repo, is none.'''
        try:
            return self.source.tracked_under(artifact) == [artifact]
        except SetupError:
            return False

    def coverage(self, label: str, line: str) -> None:
        rest = split_row(line, 2)[1]
        listed = [s.strip() for s in rest.split(',')] if rest.strip().lower() != 'none' else []
        if '|' in rest or any(s not in self.p.ids for s in listed):
            self.broken(line, 'coverage line')  # its release stays uncovered (fail_safe)
            return
        self.covered[label] = listed
        for sid in listed:
            self.flag(sid, f'{label}: its coverage line names it', f'{label}: its coverage line names it')

    def row(self, item: str, line: str) -> None:
        row = split_row(line, 7, TRIAGE_QUOTES) if item in self.blocks or item in self.bullets else None
        verdict = row[1].upper() if row else ''
        sid = given(row[2]) if row else ''
        if not (row is not None and verdict in TRIAGE_VERDICTS
                and (sid in self.p.ids or (verdict == 'NOISE' and not sid))
                and (verdict != 'NOISE' or given(row[6]))):
            self.broken(line, 'row')  # a broken bullet row falls back to the bullet's hints
            return
        self.answered.add(item)
        guide_ok = self.files.find_any(self.p.index['quotes']['guide'], unquote(row[4])) is not None
        source_ok = self.source_found(item, unquote(row[5]))
        if verdict == 'NOISE':
            # A NOISE row's failed quote, its source quote or a guide quote it
            # gives, never clears its item: UNSURE for its section and every
            # candidate or hint.
            if not source_ok or (unquote(row[4]) and not guide_ok):
                self.failed += 1
                self.notes.append(f'quote not found, NOISE becomes UNSURE: {line}')
                why = f"its NOISE row's {'guide' if source_ok else 'source'} quote was not found"
                if sid:
                    self.flag(sid, f'{item}: {why}', f'{self.named(item)}: {why}: {line}', item)
                if item in self.blocks:
                    self.candidates(item, f'{item}: {why}', f'{self.named(item)}: {why}: {line}')
                elif not sid or self.bullets[item]['hints']:
                    self.fallback(item, why, line)
            return
        ok = guide_ok and source_ok
        if not ok:
            self.failed += 1
            self.notes.append(f'quote not found, {verdict} becomes UNSURE: {line}')
        why = f'{item}: {verdict}' + ('' if ok else ', quote not found')
        self.flag(sid, why, f'{self.named(item)}: {line}', item)
        if not ok and item in self.blocks:  # a failed quote clears none of the block's candidates either
            self.candidates(item, why, f'{self.named(item)}: {line}')

    def fail_safe(self) -> list[str]:
        '''Silence never counts as NOISE: each block with no row and each
        release with no coverage line, or none that parses, goes to verify,
        and so does each candidate of an answered block a broken line names.
        A broken line that names nothing holds the whole packet. Returns the
        blocks and releases left out.'''
        for label in self.spoiled:
            self.covered.pop(label, None)
        for item, b in self.blocks.items():
            if item not in self.answered:
                for sid in b['candidates']:
                    self.flag(sid, f'{item}: no row', f'{self.named(item)}: no row')
        for item, why, detail in self.broken_blocks:
            if item in self.answered:
                self.candidates(item, why, detail)
        for label, r in self.releases.items():
            if label in self.covered:
                continue
            why = f'{label}: ' + ('its coverage line does not parse' if label in self.spoiled else 'no coverage line')
            for sid in r['hits']:
                hinting = '; '.join(f"\"{b['text']}\"" for b in r['bullets'] if sid in b['hints'])
                self.flag(sid, why, f'{why}; its bullets that hint at it: {hinting}')
            if not r['hits']:
                self.owner.append((label, f"{why}, and its bullets hit no section's terms"))
        why = 'a row that does not parse names no section, block or bullet'
        for line in self.stray:
            for sid in self.scope:
                self.flag(sid, why, f'{why}: {line}')
        return [i for i in self.blocks if i not in self.answered] + [r for r in self.releases if r not in self.covered]


def settle_triage(p: Packet, repo: Path) -> Settled:
    '''Triage: R8.4's fail-safe rules, and the ADVANCES rows a file in the
    checkout at repo could use. A replay packet prints what it found and no
    command, and its settled.json is never written (settle).'''
    t = Tally(p, repo)
    replay = bool(p.index.get('replay'))
    for line in report_lines(p.report):
        first = (split_row(line, 2) or [''])[0]
        if first.upper() == ADVANCES:
            t.advances_row(line)
        elif first in t.releases:
            t.coverage(first, line)
        else:
            t.row(first, line)
    omitted = t.fail_safe()
    index, order = p.index, p.ids
    reference_only = set(index.get('reference_only', []))
    flagged = sorted(t.flags, key=order.index)
    pending = [sid for sid in flagged if sid not in reference_only]
    waiting = [sid for sid in flagged if sid in reference_only]
    held = set(index['held'])
    capped = [release for release, _ in t.owner if release is not None]
    labels = sorted(t.releases, key=version_key)
    if capped:
        oldest = min(capped, key=version_key)
        labels = [label for label in labels if version_key(label) < version_key(oldest)]
    target = labels[-1] if labels else None
    # A group's blocks also wait while a section a row for one of them flagged,
    # in any group, is flagged: another group's verify packet never carries them.
    crossing = {b['group'] for b in index['blocks'] if any(s in t.flags for s in t.by_block.get(b['item'], ()))}
    rebaseline = {gid: [b['ref'] for b in index['blocks'] if b['group'] == gid]
                  for gid, sids in index['groups'].items()
                  if any(b['group'] == gid for b in index['blocks'])
                  and not any(s in t.flags or s in held for s in sids) and gid not in crossing}
    cleared = [sid for sid in t.scope if sid not in t.flags and sid not in held]

    out = [f'cc-guide settle: triage, {p.folder}',
           f'report: {len(t.answered)} item(s) answered, {len(t.covered)} of {len(t.releases)} release(s) covered; '
           f'{t.failed} quote(s) not found; {t.unparseable} unparseable line(s); {len(omitted)} left out']
    out += [f'  {n}' for n in t.notes]
    out += [f'  {ADVANCES} unverified: {line}' for line in t.unverified]
    out += [f"{ADVANCES} {a['item']} -> {a['artifact']}: {a['line']}" for a in t.advances.values()]
    out += [f'UNSURE or TOUCHES {sid}: ' + '; '.join(dict.fromkeys(t.flags[sid])) for sid in pending]
    if pending:
        out.append(f"pending for the move: {' '.join(pending)}")
    out += [f'reference-only, waits for its audit: {sid}' for sid in waiting]
    out += [f'owner: {o}' for _, o in t.owner]
    if held:
        out.append(f"held by a missing page: {' '.join(sorted(held, key=order.index))}")
    steps = [command(p, 'baseline', 'rebaseline', gid, *refs, '--head', index['head'])
             for gid, refs in rebaseline.items()]
    if target or pending:
        steps.append(command(p, 'baseline', 'triaged', '--from', str(p.folder)))
    if replay:
        out.append('replay: no commands, and no settled.json; it records nothing')
    elif steps:
        out.append('then, in this order (R8.8):')
        out += [f'  {s}' for s in [*steps, command(p, 'baseline', 'stamp'), command(p, 'lint'), CONFORMANCE]]
    else:
        out.append('nothing to record')
    if index.get('next_through') and not replay:
        out.append('next range, once these commands are run: '
                   + command(p, 'packets', '--triage', '--through', index['next_through']))
    saved = None if replay else {
        'mode': 'triage', 'triaged_to': target, 'pending': pending, 'reference_only': waiting, 'cleared': cleared,
        'held': sorted(held, key=order.index), 'advances': list(t.advances.values()),
        'rows': {sid: list(dict.fromkeys(t.evidence[sid])) for sid in pending}}
    return Settled(out, not t.failed and not t.unparseable and not omitted and not t.unverified, saved)


# ---- verify and audit (R8.5, R8.6, R8.8) ------------------------------------

def section_at(p: Packet, line: int) -> str | None:
    '''The section whose lines hold a guide line, by the ranges the packet
    gives its verifier; None before the first section or past the guide's
    last line.'''
    return next((sid for sid, (first, last) in p.spans.items() if first <= line <= last), None)


def todo_reaches(guide: str) -> list[tuple[int, int]]:
    '''R8.5: each TODO(owner)'s reach, 1-based and inclusive. The guide's
    one TODO names "the first bullet below", so a TODO reaches from its own
    line through the first list item after it outside fenced code, with its
    continuation lines and nested content, or to the end of its section when
    no list item follows; never past its section. A TODO in fenced code is
    an example, not one.'''
    lines = guide.split('\n')
    fenced = fenced_lines(lines)  # 0-based
    spans = list(section_lines(guide).values())
    out = []
    for n, text in enumerate(lines, start=1):
        if TODO not in text or n - 1 in fenced:
            continue
        end = next((e for s, e in spans if s <= n <= e), None)
        if end is None:
            continue
        item = next((m for m in range(n + 1, end + 1)
                     if m - 1 not in fenced and LIST_ITEM_RE.match(lines[m - 1])), None)
        if item is None:
            out.append((n, end))
            continue
        indent = len(lines[item - 1]) - len(lines[item - 1].lstrip())
        last, blank = item, False
        for m in range(item + 1, end + 1):
            s = lines[m - 1]
            if not s.strip():
                blank = True
                continue
            deeper = len(s) - len(s.lstrip()) > indent
            if not (deeper or (not blank and not BLOCK_START_RE.match(s))):
                break
            last, blank = m, False
        out.append((n, last))
    return out


def review_verdict(field: str) -> str:
    '''A verify or audit row's verdict, in VERIFY_VERDICTS' letter case.'''
    return field.upper().replace('(MECHANISM STALE)', '(mechanism STALE)')


def review_fits(rest: list[str]) -> bool:
    '''Whether a verify or audit row's fields after its claim open with a
    verdict and a doc reference, or `-` for none.'''
    return review_verdict(rest[0]) in VERIFY_VERDICTS and (not given(rest[1]) or bool(DOC_REF_RE.fullmatch(rest[1])))


def settle_review(p: Packet, hold: tuple[str, ...]) -> Settled:
    '''verify and audit: R8.5's A/B/C report under R8.8's discard rule.'''
    index = p.index
    scope, cleared = index['sections'], index.get('cleared', [])
    files = QuoteFiles(p.folder)
    docs = [QuoteFiles(Path(root)) for root in index['quotes']['docs']]
    reaches = todo_reaches(p.guide)

    def found(ref_field: str, quote: str) -> bool:
        '''A doc quote counts in the packet's changelog.md or a page of the
        snapshot, never in the report, the guide copy or the index.'''
        ref = DOC_REF_RE.fullmatch(ref_field)
        if ref is None or not quote:
            return False
        if ref.group(1) in index['quotes']['changelog']:
            return files.find(ref.group(1), quote) is not None
        return any(d.find(ref.group(1), quote) is not None for d in docs)

    corrections, owner, unverified, changelog = [], [], [], []
    confirmed = 0
    held = set(index.get('held', [])) | set(hold)
    answered: set[str] = set()
    whole_held = False

    def hold_inside(sid: str) -> None:
        '''A row holds its section only inside the packet's sections: the run
        neither reviews nor advances any other, and its triage may have
        advanced it already.'''
        if sid in scope:
            held.add(sid)

    for line in report_lines(p.report):
        first = (split_row(line, 2) or [''])[0]
        if first == 'B':
            row = split_row(line, 4)
            if row is None or not (LABEL_RE.fullmatch(given(row[1])) and given(row[2])
                                   and CHANGELOG_REF_RE.fullmatch(row[3])):
                unverified.append(f'unparseable: {line}')
            else:
                changelog.append(' | '.join(row[1:]))
            continue
        if first == 'C':
            omission = given(split_row(line, 2)[1])
            if omission:
                owner.append(f'omission: {omission}')
            else:
                unverified.append(f'unparseable: {line}')
            continue
        if first in p.ids:  # `<section> | none`: the section holds no checkable claim
            if not none_line(line):
                unverified.append(f'unparseable: {line}')
                if not none_with_words(line):  # `none` and more words answers nothing, but holds nothing either
                    hold_inside(first)
            elif first in scope:
                answered.add(first)
            # one for a section outside the packet's sections says nothing this run reviews, so it holds nothing
            continue
        m = LINE_REF_RE.fullmatch(first)
        row = split_row(line, 6, VERIFY_QUOTES, review_fits) if m else None
        verdict = review_verdict(row[2]) if row else ''
        n = int(m.group(1)) if m else 0
        last = int(m.group(2)) if m and m.group(2) else n
        # a range names its section only when both its ends fall in it
        sid = section_at(p, n) if m and n <= last and section_at(p, last) == section_at(p, n) else None
        if row is None or verdict not in VERIFY_VERDICTS or sid is None:
            unverified.append(f'unparseable: {line}')
            if sid is None:
                whole_held = True
            else:
                hold_inside(sid)
            continue
        quote, wording = unquote(row[4]), given(row[5])
        if (quote or verdict not in ('NOT FOUND', 'JUDGMENT')) and not found(row[3], quote):
            unverified.append(f'quote not found, discarded: {line}')
            if verdict in (*CORRECTIONS, MECHANISM):
                hold_inside(sid)
            continue
        if verdict in CORRECTIONS and not wording:
            unverified.append(f'no proposed wording, discarded: {line}')
            hold_inside(sid)
            continue
        answered.add(sid)
        where = f'L{n}' + (f'-{last}' if last != n else '') + f' {sid} {verdict}'
        near = any(a <= last and n <= b for a, b in reaches)
        if verdict == 'CONFIRMED':
            confirmed += 1
        elif verdict in CORRECTIONS and sid not in scope:
            owner.append(f"{where} (outside this packet's sections, so it holds nothing; /cc-guide verify {sid} "
                         f'reviews it): {row[1]} → {wording}')
        elif verdict in CORRECTIONS and not near:
            corrections.append((sid, f'{where}: {row[1]} → {wording} ({row[3]}: "{quote}")'))
        elif verdict in CORRECTIONS:  # listed for the owner, so it holds its section
            owner.append(f'{where} (next to a TODO(owner), report-only): {row[1]} → {wording}')
            held.add(sid)
        else:
            owner.append(f'{where}: {row[1]}' + (f' ({row[3]}: "{quote}")' if quote else ''))
            if verdict == MECHANISM:  # a judgment whose mechanism moved waits for the owner
                hold_inside(sid)
    if whole_held:
        held |= set(scope)
    left = [sid for sid in scope if sid not in answered]
    held |= set(left)
    fixed = list(dict.fromkeys(sid for sid, _ in corrections))
    resolved = {sid for sid in [*scope, *cleared] if sid not in held}
    ready = [b for b in index['blocks'] if set(b['candidates']) <= resolved]
    # baseline rebaselines a page's changed and missing blocks together, so a
    # page that keeps one unresolved waits whole (R7)
    waiting = {b['page'] for b in index['blocks'] if b['kind'] != 'new' and b not in ready}
    refs = [b['ref'] for b in ready if b['page'] not in waiting]
    mode = index['mode']
    out = [f"cc-guide settle: {mode} {index['group']}, {p.folder}",
           f'report: {confirmed} confirmed, {len(corrections)} correction(s), {len(owner)} owner\'s call, '
           f'{len(unverified)} unverified']
    out += ['corrections, to apply to the guide in the working tree:'] + [f'  {c}' for _, c in corrections]
    out += ["owner's call, never applied:"] + [f'  {o}' for o in owner]
    out += ['unverified, discarded:'] + [f'  {u}' for u in unverified]
    out += ['changelog items (B):'] + [f'  {c}' for c in changelog]
    if left:
        out.append(f"{LEFT_OUT}, so held: {' '.join(left)}")
    shown = [sid for sid in scope if sid in held]
    if shown:
        out.append(f"held, neither advanced nor audited: {' '.join(shown)}")
    steps = []
    if fixed:
        steps.append(command(p, 'baseline', 'accept', *fixed, '--substantive') + '   # only the sections you changed')
    if refs:
        steps.append(command(p, 'baseline', 'rebaseline', index['group'], *refs, '--head', index['head']))
    # a section checked past the triage's target is not advanced backwards
    target, checked = index.get('advance_to'), index.get('checked', {})
    advance = [sid for sid in scope if sid not in held
               and not (target and sid in checked and version_key(checked[sid]) > version_key(target))]
    if mode == 'audit' and not any(sid in held for sid in scope):
        steps.append(command(p, 'baseline', 'audited', index['group'], '--to', index['head']))
    elif mode == 'verify' and target and advance:
        steps.append(command(p, 'baseline', 'advance', *advance, '--to', target))
    steps += [command(p, 'baseline', 'stamp'), command(p, 'lint'), CONFORMANCE]
    out.append('then, in this order (R8.8), once every correction is applied; for one you leave for the owner, '
               'settle again with --hold <section>, which holds the section and keeps its accept:')
    out += [f'  {s}' for s in steps]
    out.append('a correction that resolves a conformance gap removes its [[exception]] from '
               'build/cc_guide/conformance.toml in the same change; lint\'s STALE lines then name the citing files '
               'of each section whose `changed` moved')
    return Settled(out, not unverified and not left, None)


# ---- files (R8.7, R8.8) -----------------------------------------------------

STAMP_RE = re.compile(rf'@{STAMP_PATTERN}')


def unstamped(text: str) -> list[str]:
    '''A file's lines, each citation-shaped line's stamp masked: the one
    thing `baseline cite` rewrites.'''
    return [STAMP_RE.sub('@', line) if CITE_SHAPED_RE.match(line) else line for line in text.split('\n')]


def same_file(p: Packet, repo: Path) -> bool:
    '''Whether the file in the checkout at repo is still the packet's copy,
    which the verifier read, apart from its citation's stamp.'''
    copy = p.folder / p.index['copy']
    text = Source(repo).read(p.index['file'])
    return copy.is_file() and text is not None and unstamped(text) == unstamped(read_utf8(copy))


def covered_changes(p: Packet, repo: Path) -> list[str]:
    '''The covered files that moved since the packet was built (spec B4),
    as sorted repo paths: one whose text in the checkout at repo differs from
    the packet's copy or is gone, and one that the skill has gained or lost.
    A packet made before covered files, with no `covered` key, has none, so
    an older packet is never held for it. A git failure, or a covered file
    that is not UTF-8, is a SetupError, as it is for `same_file`.'''
    held = p.index.get('covered')
    if held is None:
        return []
    source = Source(repo)
    now = covered_files(source, p.index['file'])
    moved = set(held) ^ set(now)
    for name in set(held) & set(now):
        copy = p.folder / held[name]
        if not copy.is_file() or source.read(name) != read_utf8(copy):
            moved.add(name)
    return sorted(moved)


def settle_files(p: Packet, hold: tuple[str, ...], repo: Path) -> Settled:
    index = p.index
    files = QuoteFiles(p.folder)
    path = index['file']
    covered = index.get('covered') or {}
    fixable = f'{path} or the covered file its row names' if covered else path
    fixes, owner, unverified = [], [], []
    consistent = 0
    answered: set[str] = set()
    discarded = False

    def fits(rest: list[str]) -> bool:
        '''Whether a row's fields after its statement are a section the file
        cites, a quote and a verdict.'''
        return rest[0] in index['sections'] and rest[2].strip().lower() in FILES_VERDICTS

    for line in report_lines(p.report):
        first = (split_row(line, 2) or [''])[0]
        if first in index['sections']:  # `<section> | none`: no statement in the file rests on it
            if none_line(line):
                answered.add(first)
            else:
                unverified.append(f'unparseable: {line}')
                discarded = True
            continue
        row = split_row(line, 5, FILES_QUOTES, fits)
        ref = FILE_REF_RE.fullmatch(row[0]) if row else None
        verdict = row[4].strip().lower() if row else ''
        if (ref is None or ref.group(1) not in (path, *covered) or verdict not in FILES_VERDICTS
                or row[2] not in index['sections']):
            unverified.append(f'unparseable: {line}')
            discarded = True
            continue
        quote = unquote(row[3])
        if (quote or verdict != 'not covered') and files.find_any(index['quotes']['guide'], quote) is None:
            unverified.append(f'quote not found, discarded: {line}')
            discarded = discarded or verdict == 'contradicts'
            continue
        answered.add(row[2])
        if verdict == 'consistent':
            consistent += 1
        elif verdict == 'contradicts':
            fixes.append(f'{row[0]} ({row[2]}): {row[1]} (guide: "{quote}")')
        else:
            owner.append(f'{row[0]} ({row[2]}, not covered; a coverage gap?): {row[1]}')
    left = [sid for sid in index['sections'] if sid not in answered]
    moved = covered_changes(p, repo)
    reasons = (['a discarded or unparseable row might have changed it'] if discarded else []) + (
        ['a cited section was left out'] if left else []) + (['held by --hold'] if hold else []) + (
        [] if same_file(p, repo) else ['the file changed after its packet was built']) + (
        [f"covered files changed after its packet was built: {', '.join(moved)}"] if moved else [])
    out = [f'cc-guide settle: files {path}, {p.folder}',
           f'report: {consistent} consistent, {len(fixes)} contradiction(s), {len(owner)} not covered, '
           f'{len(unverified)} unverified']
    out += [f'contradictions, to fix in {fixable} in the working tree:'] + [f'  {f}' for f in fixes]
    out += ["owner's call, never applied:"] + [f'  {o}' for o in owner]
    out += ['unverified, discarded:'] + [f'  {u}' for u in unverified]
    if left:
        out.append(f"{LEFT_OUT}: {' '.join(left)}")
    steps = [command(p, 'lint'), CONFORMANCE]
    if reasons:
        out.append(f"held, not cited: {path}: {'; '.join(reasons)}")
    else:
        steps.insert(0, command(p, 'baseline', 'cite', path))
    out.append(f'then, in this order (R8.8), once every contradiction is fixed in {fixable}, unless '
               'build/cc_guide/conformance.toml records it as a deviation, which stays as it is; for one you leave '
               f'for the owner, settle again with --hold {path}, which skips its cite:')
    out += [f'  {s}' for s in steps]
    return Settled(out, not unverified and not left, None)


def settle(folder: Path, hold: Iterable[str] = (), repo: Path | None = None) -> Settled:
    '''Settle the packet in folder against its report.md. A triage also
    writes settled.json there, which `packets --verify --from` reads.
    `hold` names the sections, or the file, the session leaves for the
    owner: they are held as a discarded correction holds them. A files
    packet's copy is compared with its file in the checkout at repo,
    REPO by default, and a triage's ADVANCES artifacts are looked up there.
    A replay triage writes no settled.json.'''
    p = read_packet(folder)
    mode = p.index.get('mode')
    hold = tuple(dict.fromkeys(hold))
    if mode == 'triage':
        if hold:
            raise SetupError('--hold goes with a verify, audit or files packet')
        result = settle_triage(p, repo or REPO)
        if result.saved is not None:  # a replay records nothing
            (folder / SETTLED).write_text(json.dumps(result.saved, indent=1) + '\n', encoding='utf-8')
        return result
    if mode in ('verify', 'audit'):
        unknown = [h for h in hold if h not in p.index['sections']]
        if unknown:
            raise SetupError(f"--hold {' '.join(unknown)}: not a section this packet reviews "
                             f"({', '.join(p.index['sections'])})")
        return settle_review(p, hold)
    if mode == 'files':
        other = [h for h in hold if h != p.index['file']]
        if other:
            raise SetupError(f"--hold {' '.join(other)}: a files packet holds only its file, {p.index['file']}")
        return settle_files(p, hold, repo or REPO)
    raise SetupError(f'{folder / INDEX}: unknown mode {mode!r}')
