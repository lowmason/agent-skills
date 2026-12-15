'''Guide section tiers (upkeep spec section 3): a section is tracked when a
citation outside specs/ and build/cc_guide/, a conformance [[check]] or
[[exception]], or a manifest [[probe]] names it. Any other section is
reference only. The tool computes the tier; nobody keeps a list.'''
import tomllib

from guide import Citation, read_citations, sections
from state import CONFORMANCE, Manifest, SetupError, Source, citing_files

# Citations under these trees document the tool and its fixtures, not the repo's artifacts.
TIER_EXCLUDED = ('specs/', 'build/cc_guide/')


def tracked(citations: list[Citation], conformance: dict, manifest: Manifest) -> set[str]:
    '''The sections a citation outside TIER_EXCLUDED, a [[check]], an
    [[exception]] or a [[probe]] names. `conformance` is the parsed TOML.'''
    ids = {sid for c in citations if not c.path.startswith(TIER_EXCLUDED) for sid in c.ids}
    for key in ('check', 'exception'):
        ids.update(sid for entry in conformance.get(key, []) for sid in entry.get('sections', []))
    ids.update(sid for secs, _ in manifest.probes.values() for sid in secs)
    return ids


def reference_only(guide_text: str, tracked_ids: set[str]) -> list[str]:
    '''The guide's section IDs not in tracked_ids, in guide order.'''
    return [s.id for s in sections(guide_text) if s.id not in tracked_ids]


def read_reference_only(source: Source, manifest: Manifest, guide_text: str) -> list[str]:
    '''Reads the citing files and CONFORMANCE through source, then returns
    the reference-only sections.'''
    citations, _ = read_citations(citing_files(source, manifest.guide))
    try:
        conformance = tomllib.loads(source.require(CONFORMANCE))
    except tomllib.TOMLDecodeError as exc:
        raise SetupError(f'{CONFORMANCE}: not valid TOML ({exc})') from None
    return reference_only(guide_text, tracked(citations, conformance, manifest))
