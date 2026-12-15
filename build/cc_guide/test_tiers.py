'''Tests for tiers.py: which guide sections are tracked and which are
reference only (upkeep spec section 3).'''
from guide import Citation
from cc_fixtures import (GUIDE_PATH, MANIFEST_TOML, fixture_repo, guide_text,  # noqa: F401
                         isolated_home)
import state
from state import parse_manifest
from tiers import read_reference_only, reference_only, tracked

PROBE_TABLE = "\n[[probe]]\nid = 'p1'\nsections = ['beta.reference']\nfiles = []\n"


def manifest():
    return parse_manifest(MANIFEST_TOML)


def manifest_with_probe(sections):
    table = PROBE_TABLE.replace("['beta.reference']", repr(sections))
    return parse_manifest(MANIFEST_TOML + table)


def test_a_section_cited_outside_specs_and_cc_guide_is_tracked():
    cits = [Citation('agents/x.md', 3, ('alpha.overview',), '2.1.900')]
    assert tracked(cits, {}, manifest()) == {'alpha.overview'}


def test_a_citation_under_specs_or_build_cc_guide_tracks_nothing():
    cits = [Citation('specs/a.md', 1, ('alpha.overview',), '2.1.900'),
            Citation('build/cc_guide/notice.sh', 2, ('beta.overview',), '2.1.900')]
    assert tracked(cits, {}, manifest()) == set()


def test_check_exception_and_probe_sections_are_tracked():
    reg = {'check': [{'sections': ['alpha.reference']}], 'exception': [{'sections': ['beta.overview']}]}
    m = manifest_with_probe(['beta.reference'])
    assert tracked([], reg, m) == {'alpha.reference', 'beta.overview', 'beta.reference'}


def test_kinds_tables_track_nothing():
    reg = {'kinds': {'skill': {'sections': ['alpha.overview']}}}
    assert tracked([], reg, manifest()) == set()


def test_reference_only_lists_untracked_sections_in_guide_order():
    assert reference_only(guide_text(), {'alpha.reference'}) == [
        'alpha.overview', 'beta.overview', 'beta.reference']


def test_every_id_of_one_citation_is_tracked():
    cits = [Citation('hooks/g.sh', 2, ('alpha.overview', 'beta.reference'), '2.1.900')]
    assert tracked(cits, {}, manifest()) == {'alpha.overview', 'beta.reference'}


def test_a_path_that_only_starts_like_an_excluded_tree_still_tracks():
    cits = [Citation('specsheet/a.md', 1, ('alpha.overview',), '2.1.900'),
            Citation('build/cc_guide_extra/a.py', 1, ('beta.overview',), '2.1.900')]
    assert tracked(cits, {}, manifest()) == {'alpha.overview', 'beta.overview'}


def test_a_nested_path_under_an_excluded_tree_tracks_nothing():
    cits = [Citation('specs/guides/a.md', 1, ('alpha.overview',), '2.1.900'),
            Citation('build/cc_guide/probe_streams/a.py', 1, ('beta.overview',), '2.1.900')]
    assert tracked(cits, {}, manifest()) == set()


def test_an_exception_or_probe_alone_tracks_its_sections():
    assert tracked([], {'exception': [{'sections': ['alpha.reference']}]}, manifest()) == {'alpha.reference'}
    assert tracked([], {}, manifest_with_probe(['beta.reference'])) == {'beta.reference'}


def test_a_check_or_exception_without_sections_tracks_nothing():
    assert tracked([], {'check': [{}], 'exception': [{}]}, manifest()) == set()


def test_reference_only_is_empty_when_every_section_is_tracked():
    assert reference_only(guide_text(), {'alpha.overview', 'alpha.reference', 'beta.overview',
                                         'beta.reference'}) == []


def test_read_reference_only_reads_citations_and_conformance_through_the_source(tmp_path):
    cite = '#!/bin/sh\n# cc-guide: alpha.overview @2.1.900\nexit 0\n'
    repo = fixture_repo(tmp_path / 'repo', {
        GUIDE_PATH: guide_text(), state.MANIFEST: MANIFEST_TOML,
        state.CONFORMANCE: "[[check]]\nsections = ['beta.overview']\n",
        'hooks/g.sh': cite, 'specs/p.sh': cite.replace('alpha.overview', 'beta.reference')})
    source = state.Source(repo)
    found = read_reference_only(source, parse_manifest(MANIFEST_TOML), source.require(GUIDE_PATH))
    assert found == ['alpha.reference', 'beta.reference']


def test_reference_only_keeps_guide_order_when_it_is_not_alphabetical():
    text = '\n'.join(['## 1. Zeta', '<!-- cc: zeta.one -->', '', '## 2. Alpha', '<!-- cc: alpha.one -->', ''])
    assert reference_only(text, set()) == ['zeta.one', 'alpha.one']
