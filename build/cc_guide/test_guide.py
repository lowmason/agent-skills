'''Tests for guide.py: sections and anchors, text hashes, terms and the
stamp region (drift spec R1, R2.3, R3.6). Two tests read the real guide.'''
from pathlib import Path

import pytest

import guide
from cc_fixtures import FENCE, FIXTURE_STAMP, GUIDE_IDS, TILDE, guide_text, isolated_home  # noqa: F401

REPO = Path(__file__).resolve().parents[2]
REAL_GUIDE = REPO / 'specs/guides/claude-code-customization-guide.md'


def by_id(text):
    return {s.id: s for s in guide.sections(text)}


def test_sections_are_the_unfenced_level_two_and_three_headings():
    found = guide.sections(guide_text())
    assert [s.id for s in found] == GUIDE_IDS
    assert [s.parent for s in found] == [None, '## 1. Alpha', None, '## 2. Beta']


def test_a_level_two_section_runs_to_its_first_subsection_without_its_anchor():
    assert by_id(guide_text())['alpha.overview'].text == (
        '## 1. Alpha\n\nAlpha uses `ALPHA_TOOL`, `if` and `true`.\n')


def test_a_fenced_hash_line_stays_inside_its_section():
    reference = by_id(guide_text())['alpha.reference']
    assert '## not a heading inside a fence' in reference.text
    assert '## not a heading inside a fence' not in reference.prose


def test_a_heading_in_a_tilde_or_an_indented_fence_is_no_section():
    text = '\n'.join(['## A', '<!-- cc: a.one -->', TILDE, '## not a heading', TILDE,
                      '  ' + FENCE, '### nor this', '  ' + FENCE])
    assert [s.heading for s in guide.sections(text)] == ['## A']


def test_an_anchor_like_line_inside_a_fence_is_no_stray_anchor():
    text = '\n'.join(['## A', '<!-- cc: a.one -->', FENCE + 'markdown', '<!-- cc: a.sample -->', FENCE])
    assert guide.anchor_problems(text) == []


def test_anchor_problems_name_missing_malformed_repeated_and_stray_anchors():
    text = '\n'.join(['## A', '<!-- cc: a.one -->', '### B', 'body', '### C',
                      '<!-- cc: Bad_ID -->', '### D', '<!-- cc: a.one -->', '',
                      '<!-- cc: a.two -->'])
    assert guide.anchor_problems(text) == [
        "guide line 3: heading '### B' has no anchor on its next line",
        "guide line 6: malformed anchor '<!-- cc: Bad_ID -->'",
        'guide line 8: anchor a.one repeats line 2',
        'guide line 10: anchor is not directly under a heading',
    ]


def test_a_repeated_anchor_ids_only_its_first_heading():
    '''Every reader keys sections by ID, so a repeat must not merge two
    sections into one entry (owner ruling, plan 39).'''
    text = '\n'.join(['## A', '<!-- cc: a.one -->', 'Alpha.', '## B', '<!-- cc: a.one -->', 'Beta.'])
    found = guide.sections(text)
    assert [(s.heading, s.id) for s in found] == [('## A', 'a.one'), ('## B', None)]
    assert found[1].text == '## B\nBeta.'


def test_scan_returns_the_sections_and_each_problems_line_and_id():
    text = '\n'.join(['## A', '<!-- cc: a.one -->', '### B', 'body', '### C',
                      '<!-- cc: Bad_ID -->', '### D', '<!-- cc: a.one -->', '',
                      '<!-- cc: a.two -->'])
    found, problems = guide.scan(text)
    assert [s.id for s in found] == ['a.one', None, None, None]
    assert problems == [
        guide.AnchorProblem(3, None, "heading '### B' has no anchor on its next line"),
        guide.AnchorProblem(6, None, "malformed anchor '<!-- cc: Bad_ID -->'"),
        guide.AnchorProblem(8, 'a.one', 'anchor a.one repeats line 2'),
        guide.AnchorProblem(10, None, 'anchor is not directly under a heading'),
    ]


def test_the_fixture_guide_has_no_anchor_problems():
    assert guide.anchor_problems(guide_text()) == []


def test_text_hash_ignores_rewrapping_but_not_words():
    h = guide.text_hash('## A\nOne two\nthree.')
    assert h.startswith('sha256:') and len(h) == len('sha256:') + 64
    assert guide.text_hash('## A   One\n\ntwo three.') == h
    assert guide.text_hash('## A\nOne two\nfour.') != h


@pytest.mark.parametrize('line, spans', [
    ('`if` and `foo`', ['if', 'foo']),
    ('| `shell` | `bash` or `powershell` for `` !`command` `` preprocessing |',
     ['shell', 'bash', 'powershell', '!`command`']),
    ('`` !`command` `` (inline) or a ```` ```! ```` fenced block runs',
     ['!`command`', '```!']),
    ('an unmatched `` run, then `x`', ['x']),
])
def test_code_spans_pair_backtick_runs_as_commonmark_does(line, spans):
    assert guide.code_spans(line) == spans


def test_terms_keep_three_to_sixty_characters_and_drop_stop_terms():
    assert guide.section_terms(by_id(guide_text())['alpha.overview']) == {'ALPHA_TOOL'}


def test_terms_keep_three_and_sixty_characters_and_drop_two_and_sixty_one():
    sixty, sixty_one = 'x' * 60, 'y' * 61
    text = '\n'.join(['## A', '<!-- cc: a.one -->', f'`ab` `abc` `{sixty}` `{sixty_one}`'])
    assert guide.section_terms(guide.sections(text)[0]) == {'abc', sixty}


def test_terms_skip_fenced_code_and_apply_extra_and_exclude_terms():
    reference = by_id(guide_text())['alpha.reference']
    assert guide.section_terms(reference) == {'ALPHA_ENV', 'a `tick` inside'}
    assert guide.section_terms(reference, extra=['alpha-mode'], exclude=['a `tick` inside']) == {
        'ALPHA_ENV', 'alpha-mode'}


def test_the_stamp_region_reads_and_rewrites_between_its_markers():
    text = guide_text()
    assert guide.stamp_content(text) == FIXTURE_STAMP
    rewritten = guide.with_stamp(text, '> New stamp.')
    assert guide.stamp_content(rewritten) == '> New stamp.'
    assert rewritten.replace('> New stamp.', FIXTURE_STAMP) == text


@pytest.mark.parametrize('broken', [
    lambda t: t.replace(guide.STAMP_CLOSE, ''),
    lambda t: t.replace(guide.STAMP_OPEN, guide.STAMP_OPEN + '\n' + guide.STAMP_OPEN),
    lambda t: t.replace(guide.STAMP_OPEN, '\0').replace(guide.STAMP_CLOSE, guide.STAMP_OPEN).replace('\0', guide.STAMP_CLOSE),
    lambda t: t.replace(guide.STAMP_OPEN, FENCE + '\n' + guide.STAMP_OPEN + '\n' + FENCE),
])
def test_a_missing_doubled_reversed_or_fenced_marker_means_no_region(broken):
    assert guide.stamp_content(broken(guide_text())) is None


def test_with_stamp_raises_without_a_region():
    with pytest.raises(ValueError) as err:
        guide.with_stamp('## A\n', '> New stamp.')
    assert str(err.value) == 'the guide has no stamp region'


REFERENCE = {'release': '2.1.345', 'date': '2026-12-10'}


def stamp_state(checked=None, audited=None):
    '''A format-4 state of two sections, with the reference at 2.1.345.'''
    audit = audited or {'a.one': {'release': '2.1.9', 'date': '2026-08-01'},
                        'a.two': {'release': '2.1.10', 'date': '2026-09-05'}}
    check = checked or {'a.one': REFERENCE, 'a.two': REFERENCE}
    return {'reference': dict(REFERENCE),
            'sections': {sid: {'checked': check[sid], 'audited': audit[sid]} for sid in check}}


def test_the_stamp_states_the_reference_release_not_the_lowest_checked():
    s = stamp_state(checked={'a.one': {'release': '2.1.350', 'date': '2026-12-11'},
                             'a.two': {'release': '2.1.300', 'date': '2026-11-01'}})
    assert guide.render_stamp(s, []).startswith(
        '> Checked against the Claude Code docs and changelog through 2.1.345 on 2026-12-10; oldest')


def test_the_stamp_names_held_sections():
    assert '; 1 section held below it; oldest full re-verification' in guide.render_stamp(stamp_state(), ['a.one'])
    assert '; 2 sections held below it; oldest full re-verification' in guide.render_stamp(
        stamp_state(), ['a.one', 'a.two'])
    assert 'held' not in guide.render_stamp(stamp_state(), [])


def test_render_stamp_breaks_a_tie_on_the_other_field():
    '''Equal `audited` dates go to the older release.'''
    s = stamp_state(audited={'a.one': {'release': '2.1.10', 'date': '2026-08-01'},
                             'a.two': {'release': '2.1.9', 'date': '2026-08-01'}})
    assert guide.render_stamp(s, []) == (
        '> Checked against the Claude Code docs and changelog through 2.1.345 on 2026-12-10; '
        'oldest full re-verification 2026-08-01, at 2.1.9.')


def test_render_stamp_names_the_oldest_audited():
    assert guide.render_stamp(stamp_state(), ['a.two']) == (
        '> Checked against the Claude Code docs and changelog through 2.1.345 on 2026-12-10; '
        '1 section held below it; oldest full re-verification 2026-08-01, at 2.1.9.')


def test_held_sections_are_the_tracked_ones_below_the_reference_in_section_order():
    old = {'release': '2.1.300', 'date': '2026-11-01'}
    s = stamp_state(checked={'a.one': old, 'a.two': old, 'a.three': REFERENCE, 'a.four': old},
                    audited={sid: {'release': '2.1.9', 'date': '2026-08-01'}
                             for sid in ('a.one', 'a.two', 'a.three', 'a.four')})
    assert guide.held_sections(s, ['a.two']) == ['a.one', 'a.four']
    assert guide.held_sections(s, []) == ['a.one', 'a.two', 'a.four']


def test_a_section_at_or_above_the_reference_is_not_held():
    newer = {'release': '2.1.350', 'date': '2026-12-11'}
    s = stamp_state(checked={'a.one': REFERENCE, 'a.two': newer})
    assert guide.held_sections(s, []) == []


def test_a_label_names_the_checked_stamp():
    assert guide.reference_label({'release': '2.1.345', 'date': '2026-12-10'}) == (
        '> Reference only: last verified 2026-12-10, at 2.1.345. Where the docs differ, the docs win.')
    assert guide.LABEL_RE.fullmatch(guide.reference_label(REFERENCE))


def test_a_label_line_leaves_the_text_hash_unchanged():
    body = '### H\nsome text\n'
    label = guide.reference_label(REFERENCE)
    assert guide.text_hash(body) == guide.text_hash('### H\n' + label + '\nsome text\n')
    assert guide.text_hash(body) != guide.text_hash('### H\nsome other text\n')


LABELED = '\n'.join(['## A', '<!-- cc: a.one -->', 'body one', '### B', '<!-- cc: a.two -->', 'body two', ''])


def test_with_labels_adds_replaces_and_removes():
    first = guide.reference_label({'release': '2.1.300', 'date': '2026-11-01'})
    second = guide.reference_label(REFERENCE)
    added = guide.with_labels(LABELED, {'a.two': first})
    assert added == '\n'.join(['## A', '<!-- cc: a.one -->', 'body one', '### B', '<!-- cc: a.two -->', first,
                               'body two', ''])
    replaced = guide.with_labels(added, {'a.two': second})
    assert replaced.count('Reference only') == 1 and second in replaced
    assert guide.with_labels(replaced, {}) == LABELED


def test_with_labels_labels_several_sections_and_removes_only_the_dropped_one():
    both = guide.with_labels(LABELED, {'a.one': guide.reference_label(REFERENCE),
                                       'a.two': guide.reference_label(REFERENCE)})
    assert both.count('Reference only') == 2
    kept = guide.with_labels(both, {'a.one': guide.reference_label(REFERENCE)})
    assert kept.count('Reference only') == 1
    assert kept.split('\n')[2] == guide.reference_label(REFERENCE)


def test_with_labels_is_idempotent():
    labels = {'a.two': guide.reference_label(REFERENCE)}
    once = guide.with_labels(LABELED, labels)
    assert guide.with_labels(once, labels) == once


def test_real_guide_has_no_anchor_problems():
    '''build/test_check_conformance.py pins the guide's 38 IDs in order,
    read with this module's grammar (R1.2); this suite imports nothing from
    build/ (R12.1).'''
    assert guide.anchor_problems(REAL_GUIDE.read_text(encoding='utf-8')) == []


def test_held_sections_compare_releases_as_versions_not_strings():
    low = {'release': '2.1.9', 'date': '2026-11-01'}
    s = stamp_state(checked={'a.one': low, 'a.two': {'release': '2.1.100', 'date': '2026-11-02'}})
    s['reference'] = {'release': '2.1.20', 'date': '2026-12-10'}
    assert guide.held_sections(s, []) == ['a.one']
