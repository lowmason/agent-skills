'''Tests for tiers.py: which guide sections are tracked and which are
reference only (upkeep spec section 3).'''
from guide import Citation
from cc_fixtures import MANIFEST_TOML, guide_text, isolated_home  # noqa: F401
from state import parse_manifest
from tiers import reference_only, tracked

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
