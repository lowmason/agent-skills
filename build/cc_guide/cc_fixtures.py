'''Hand-written fixtures for the cc_guide suite. Never copied docs text.

Test modules import what they need; importing `isolated_home` registers that
autouse fixture in the importing module, so no test reaches the real
~/.cache. Fence strings are built from FENCE, FENCE4 and TILDE, so no line of
this file is itself a fence.
'''
import json
import os
import subprocess
import tempfile
from pathlib import Path

import pytest

FENCE = '`' * 3
FENCE4 = '`' * 4


TILDE = '~' * 3


@pytest.fixture(autouse=True)
def isolated_home(tmp_path, monkeypatch):
    '''Point HOME at a scratch directory, so a default cache path can never
    resolve into the real ~/.cache.'''
    home = tmp_path / 'home'
    home.mkdir()
    monkeypatch.setenv('HOME', str(home))
    return home


# An env-vars-style page: the Documentation Index preamble, an intro, a table
# with a repeated, an empty and a pipe-escaping first cell, every fence shape
# R3.1 names, and a repeated heading path.
ENV_PAGE = '\n'.join([
    '> ## Documentation Index',
    '> Fixture page index: https://docs.example.invalid/llms.txt',
    '> A hand-written stand-in for the docs preamble.',
    '',
    '# Environment variables',
    '',
    '> Variables that steer the fixture tool.',
    '',
    'Set them in a [settings file](/docs/en/settings).',
    '',
    '| Variable | Purpose |',
    '| :--- | :--- |',
    '| `ALPHA_ENV` | Turns on alpha. |',
    '| `BETA_ENV` | Turns on beta; see [events](/docs/en/events). |',
    '| `PIPE_ENV` | Accepts `a\\|b`. |',
    '|  | A row with an empty first cell. |',
    '| `ALPHA_ENV` | Repeats a first cell. |',
    '',
    'Text after the table stays in the heading block.',
    '',
    '## Examples',
    '',
    FENCE + 'bash',
    '# a shell comment, not a heading',
    'export ALPHA_ENV=1',
    FENCE,
    '',
    '  ' + FENCE + 'json',
    '  # an indented fence, still code',
    '  ' + FENCE,
    '',
    TILDE,
    '## a tilde fence, not a heading',
    TILDE,
    '',
    FENCE4 + 'markdown',
    FENCE + 'python',
    '## nested, not a heading',
    FENCE,
    FENCE4,
    '',
    '## Examples',
    '',
    'A second Examples heading.',
    '',
])


# A page with no title: a lone ## whose whole body is a table.
TABLE_PAGE = '\n'.join([
    '## Settings',
    '| Key | Value |',
    '|---|---|',
    '| `alpha.mode` | fast |',
    '| `beta.mode` | slow |',
    '',
])


# A platform page: YAML front matter instead of the preamble.
PLATFORM_PAGE = '\n'.join([
    '---',
    'title: Fixture pricing',
    'url: https://platform.example.invalid/docs/en/pricing',
    '---',
    '',
    'Prices for `BETA_ENV` users.',
    '',
    '## Rates',
    '',
    'Rates move with `BetaEvent`.',
    '',
])


# A page in the MDX export the docs site served until 2026-10-20, with every
# component R3.2 rewrites: an exported script and its use, callouts, an HTML
# heading in both shapes, Steps, Tabs, an Accordion, a light and dark Frame
# image pair, an anchor, a <br />, a Card, a plain Callout and an unknown tag.
MDX_PAGE = '\n'.join([
    '> ## Documentation Index',
    '> Fixture page index: https://docs.example.invalid/llms.txt',
    '',
    'export const Widget = () => {',
    "  const label = 'script text, not page text';",
    '  return <div>{label}</div>;',
    '};',
    '',
    'export const Badge = ({children}) => <span>{children}</span>;',
    '',
    '# Widgets',
    '',
    '> How the fixture widgets work.',
    '',
    '<Note>',
    '  Widgets read `ALPHA_ENV`.',
    '',
    '  See [the reference](/docs/en/widgets#reference).',
    '</Note>',
    '',
    '<Tip>Set it before the first run.</Tip>',
    '',
    '<Widget />',
    '',
    '<h2 id="set-up">',
    '  Set up widgets',
    '</h2>',
    '',
    '<Steps>',
    '  <Step title="Install the widget">',
    '    Run the installer:',
    '',
    '    ' + FENCE + 'bash theme={null}',
    '    # a shell comment, not a heading',
    '    widget install',
    '    ' + FENCE,
    '  </Step>',
    '',
    '  <Step title="Turn it on">',
    '    Export `ALPHA_ENV=1`.',
    '  </Step>',
    '</Steps>',
    '',
    '## Platforms',
    '',
    '<Tabs>',
    '  <Tab title="macOS">',
    '    Runs under launchd.<br />Restart after an install.',
    '  </Tab>',
    '',
    '  <Tab title="Linux">',
    '    <Accordion title="If nothing starts">',
    '      Check the `ALPHA_ENV` value.',
    '',
    '      ' + FENCE + 'bash',
    '      systemctl status widget',
    '      ' + FENCE,
    '    </Accordion>',
    '  </Tab>',
    '</Tabs>',
    '',
    '<Frame caption="A caption the export drops.">',
    '  <img src="/images/widget-light.png" className="dark:hidden" alt="A widget, step *one*" />',
    '',
    '  <img src="/images/widget-dark.png" className="hidden dark:block" alt="A widget, step *one*" />',
    '</Frame>',
    '',
    '<h3 id="limits">Widget limits</h3>',
    '',
    '<span id="old-anchor" />',
    '',
    '| Limit | Value |',
    '| :--- | :--- |',
    '| `max` | 3 |',
    '',
    '<CardGroup cols={2}>',
    '  <Card title="Reference" icon="book" href="/docs/en/widgets">',
    '    Every widget key.',
    '  </Card>',
    '</CardGroup>',
    '',
    '<Warning>',
    '  Never run two widgets.',
    '</Warning>',
    '',
    '<Danger>',
    '  Two widgets lose data.',
    '</Danger>',
    '',
    '<Callout>',
    '  A plain callout.',
    '</Callout>',
    '',
    '<Mystery>An unknown tag stays as it is.</Mystery>',
    '',
])


# MDX_PAGE as the Markdown export renders it.
MARKDOWN_PAGE = '\n'.join([
    '> ## Documentation Index',
    '> Fixture page index: https://docs.example.invalid/llms.txt',
    '',
    '# Widgets',
    '',
    '> How the fixture widgets work.',
    '',
    '> [!NOTE]',
    '>',
    '> Widgets read `ALPHA_ENV`.',
    '>',
    '> See [the reference](/docs/en/widgets#reference).',
    '',
    '> [!TIP]',
    '>',
    '> Set it before the first run.',
    '',
    '## Set up widgets',
    '',
    '**1. Install the widget**',
    '',
    'Run the installer:',
    '',
    FENCE + 'bash theme={null}',
    '# a shell comment, not a heading',
    'widget install',
    FENCE,
    '',
    '**2. Turn it on**',
    '',
    'Export `ALPHA_ENV=1`.',
    '',
    '## Platforms',
    '',
    '**macOS**',
    '',
    'Runs under launchd. Restart after an install.',
    '',
    '**Linux**',
    '',
    '> **If nothing starts**',
    '>',
    '> Check the `ALPHA_ENV` value.',
    '>',
    '> ' + FENCE + 'bash',
    '> systemctl status widget',
    '> ' + FENCE,
    '',
    '![A widget, step \\*one\\*](/images/widget-light.png)',
    '',
    '### Widget limits',
    '',
    '| Limit | Value |',
    '| :--- | :--- |',
    '| `max` | 3 |',
    '',
    '> **[Reference](/docs/en/widgets)**',
    '>',
    '> Every widget key.',
    '',
    '> [!WARNING]',
    '>',
    '> Never run two widgets.',
    '',
    '> [!CAUTION]',
    '>',
    '> Two widgets lose data.',
    '',
    'A plain callout.',
    '',
    '<Mystery>An unknown tag stays as it is.</Mystery>',
    '',
])


# Three releases, newest first as the real changelog lists them. Bullets are
# indented two spaces, as on the real page (checked 2026-10-04).
CHANGELOG_TEXT = '\n'.join([
    '> ## Documentation Index',
    '> Fixture page index: https://docs.example.invalid/llms.txt',
    '',
    '# Fixture changelog',
    '',
    '* A bullet outside every release block.',
    '',
    '<Update label="2.1.902" description="October 1, 2026">',
    '  * Changed how `BETA_ENV` is read',
    '  * Fixed a crash in the fixture tool',
    '</Update>',
    '',
    '<Update label="2.1.901" description="September 20, 2026">',
    '  * Added `ALPHA_ENV` to the alpha tools',
    '</Update>',
    '',
    '<Update label="2.1.900" description="September 1, 2026">',
    '  * First fixture release',
    '</Update>',
    '',
])


# Two lines are not code pages: a translation index under /docs/_llms/, as
# the real llms.txt lists them, and a platform page.
LLMS_TEXT = '\n'.join([
    '# Fixture docs',
    '',
    '- [Tools](https://code.claude.com/docs/en/tools.md): The tools page.',
    '- [Events](https://code.claude.com/docs/en/events.md): The events page.',
    '- [Environment variables](https://code.claude.com/docs/en/env-vars.md): Variables.',
    '- [Plugin parts](https://code.claude.com/docs/en/plugins/components.md): A nested slug.',
    '- [Fixture docs in French](https://code.claude.com/docs/_llms/fr.md): An index, not a page.',
    '- [Pricing](https://platform.claude.com/docs/en/pricing.md): A platform page.',
    '',
])


# The fixture guide's sections, in heading order. Two `Reference ⚠` headings
# sit under different parents, as the real guide's two `Frontmatter reference
# ⚠` headings do.
GUIDE_IDS = ['alpha.overview', 'alpha.reference', 'beta.overview', 'beta.reference']


FIXTURE_STAMP = ('> Checked against the Claude Code docs and changelog through 2.1.900 '
                 'on 2026-09-02; oldest full re-verification 2026-09-02, at 2.1.900.')


def guide_text(stamp: str = FIXTURE_STAMP) -> str:
    '''The fixture guide, its stamp region holding `stamp`. The markers come
    from guide.py, imported here so that blocks.py's tests run without it.'''
    from guide import STAMP_CLOSE, STAMP_OPEN
    return '\n'.join([
        '# Fixture guide',
        '',
        '**A guide for the fixture tool.**',
        '',
        STAMP_OPEN,
        stamp,
        STAMP_CLOSE,
        '',
        '> First verified at 2.1.900.',
        '',
        '## 1. Alpha',
        '<!-- cc: alpha.overview -->',
        '',
        'Alpha uses `ALPHA_TOOL`, `if` and `true`.',
        '',
        '### Reference ⚠',
        '<!-- cc: alpha.reference -->',
        '',
        'Set `ALPHA_ENV`; `` a `tick` inside `` stays one span.',
        '',
        FENCE + 'bash',
        '## not a heading inside a fence',
        'echo `NOT_A_TERM`',
        FENCE,
        '',
        '## 2. Beta',
        '<!-- cc: beta.overview -->',
        '',
        '| Setting | Meaning |',
        '|---|---|',
        '| `BETA_ENV` | on |',
        '',
        FENCE + 'json',
        '{"beta": true}',
        FENCE,
        '',
        '### Reference ⚠',
        '<!-- cc: beta.reference -->',
        '',
        '`BetaEvent` fires.',
        '',
    ])


MANIFEST_TOML = '\n'.join([
    '[guide]',
    "path = 'specs/guides/claude-code-customization-guide.md'",
    '',
    '[sources]',
    "docs_base = 'https://code.claude.com/docs/en/'",
    "llms = 'https://code.claude.com/docs/llms.txt'",
    "changelog = 'https://code.claude.com/docs/en/changelog.md'",
    "platform_base = 'https://platform.claude.com/docs/en/'",
    '',
    '[cadence]',
    'changelog_days = 7',
    'probe_days = 7',
    'audit_days = 30',
    '',
    '[groups.alpha]',
    "sections = ['alpha.overview', 'alpha.reference']",
    "all = ['tools']",
    "terms = ['env-vars']",
    '',
    '[groups.beta]',
    "sections = ['beta.overview', 'beta.reference']",
    "all = ['events']",
    "terms = ['env-vars', 'platform:pricing']",
    '',
    '[[exclusion]]',
    "page = 'whats-new/*'",
    "reason = 'Duplicates the changelog.'",
    '',
])


# A section created after the bootstrap: the fixture guide gains it before
# `## 2. Beta`, and the fixture manifest lists it in group alpha. The insertion
# leaves every other section's text_hash unchanged, since the hash collapses
# whitespace.
EXTRA_ID = 'alpha.extra'


def with_extra(text: str) -> str:
    '''`text` with the extra section inserted before the `## 2. Beta` line.'''
    marker = '## 2. Beta\n'
    if marker not in text:
        raise ValueError(f'with_extra needs a {marker.strip()!r} line in the guide text')
    block = '\n'.join(['### Extra', f'<!-- cc: {EXTRA_ID} -->', '', 'Extra reads `PIPE_ENV`.', '', ''])
    return text.replace(marker, block + marker, 1)


EXTRA_MANIFEST = MANIFEST_TOML.replace("sections = ['alpha.overview', 'alpha.reference']",
                                       f"sections = ['alpha.overview', 'alpha.reference', '{EXTRA_ID}']")


# A section removed from the guide and the manifest: `without_beta_reference`
# takes it out of the fixture guide, and group beta keeps only beta.overview.
# The removal leaves beta.overview's text_hash unchanged, since the hash
# collapses whitespace.
def without_beta_reference(text: str) -> str:
    '''`text` without the `### Reference ⚠` section that anchors beta.reference.'''
    section = '\n### Reference ⚠\n<!-- cc: beta.reference -->\n\n`BetaEvent` fires.\n'
    if section not in text:
        raise ValueError('without_beta_reference needs the beta.reference section in the guide text')
    return text.replace(section, '\n', 1)


DROPPED_MANIFEST = MANIFEST_TOML.replace("sections = ['beta.overview', 'beta.reference']",
                                         "sections = ['beta.overview']")


# Both beta sections removed: group beta has left the manifest with its last
# section, and the guide ends before `## 2. Beta`.
NO_BETA_MANIFEST = MANIFEST_TOML.replace(
    "[groups.beta]\nsections = ['beta.overview', 'beta.reference']\nall = ['events']\n"
    "terms = ['env-vars', 'platform:pricing']\n\n", '')
NO_BETA_GUIDE = guide_text().split('## 2. Beta\n')[0]


def write_tree(root, files: dict) -> None:
    '''Write {relative path: text} under root.'''
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


def git(repo, *args: str) -> str:
    '''git in a fixture repo, with an identity and none of the caller's GIT_
    variables. A failure raises RuntimeError carrying git's stderr.'''
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    proc = subprocess.run(['git', '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                           '-c', 'commit.gpgsign=false', '-c', 'init.defaultBranch=main', *args],
                          cwd=repo, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        command = ' '.join(args)
        raise RuntimeError(f'git {command} failed: {proc.stderr.strip()}')
    return proc.stdout


def fixture_repo(root, files: dict):
    '''A git repo at root holding files, committed on main.'''
    root.mkdir(parents=True, exist_ok=True)
    write_tree(root, files)
    git(root, 'init', '-q')
    git(root, 'add', '-A')
    git(root, 'commit', '-qm', 'fixture')
    return root


TOOLS_PAGE = '\n'.join([
    '> ## Documentation Index',
    '> Fixture page index: https://docs.example.invalid/llms.txt',
    '',
    '# Tools',
    '',
    'The `ALPHA_TOOL` runs alpha jobs.',
    '',
    '## Options',
    '',
    '| Option | Effect |',
    '|---|---|',
    '| `--fast` | Runs fast. |',
    '',
])


EVENTS_PAGE = '\n'.join([
    '# Events',
    '',
    '`BetaEvent` fires on beta.',
    '',
    '## Payload',
    '',
    'The payload carries `BETA_ENV`.',
    '',
])


# The fixture docs directory, file name -> text, named as the cache names them.
DOCS = {
    'tools.md': TOOLS_PAGE,
    'events.md': EVENTS_PAGE,
    'env-vars.md': ENV_PAGE,
    'platform_pricing.md': PLATFORM_PAGE,
    'changelog.md': CHANGELOG_TEXT,
    'llms.txt': LLMS_TEXT,
}


# The fixture baseline: every section checked and audited at 2.1.900 on
# 2026-09-02, so 2.1.901 (2026-09-20) and 2.1.902 (2026-10-01) are untriaged.
FIXTURE_RELEASE, FIXTURE_DAY = '2.1.900', '2026-09-02'


FIXTURE_CHANGED = {'alpha.overview': '2.1.900', 'alpha.reference': '2.1.899',
                   'beta.overview': '2.1.900', 'beta.reference': '2.1.900'}


@pytest.fixture
def docs_dir(tmp_path):
    '''The fixture docs as a local directory, named as the cache names them.'''
    folder = tmp_path / 'docs'
    write_tree(folder, DOCS)
    return folder


def fixture_state(folder) -> dict:
    '''The baseline init builds for the fixture guide over a docs directory.'''
    import baseline
    import state
    return baseline.init(state.parse_manifest(MANIFEST_TOML), guide_text(), folder,
                         FIXTURE_RELEASE, FIXTURE_DAY, FIXTURE_CHANGED)


def fixture_snapshot(page: str, release: str) -> str | None:
    '''The fixture baseline's snapshot, a state.Snapshot: each page as DOCS
    holds it, whatever the release.'''
    from docs import page_file
    return DOCS.get(page_file(page))


GUIDE_PATH = 'specs/guides/claude-code-customization-guide.md'


# A conformance register that names every fixture section, so none is reference only.
FIXTURE_CONFORMANCE = f'[[check]]\nsections = {[*GUIDE_IDS, EXTRA_ID]!r}\n'


def drift_repo(root, folder):
    '''A committed fixture repo: the guide, manifest.toml, and the baseline
    init builds over `folder`.'''
    import state
    return fixture_repo(root, {GUIDE_PATH: guide_text(), state.MANIFEST: MANIFEST_TOML,
                               state.CONFORMANCE: FIXTURE_CONFORMANCE,
                               state.BASELINE: state.dump_baseline(fixture_state(folder))})


def prime_cache(cache, folder, head: str = '2.1.902', legacy: bool = False) -> None:
    '''A cache as a live check leaves it: a new generation folder holding
    folder's files under docs/ and a fetch record, with the latest link
    swapped to it. With legacy, latest/ is a real folder instead, as caches
    hold from before plan 109.'''
    import state
    cache.mkdir(parents=True, exist_ok=True)
    link = cache / state.LATEST
    root = link if legacy else Path(tempfile.mkdtemp(prefix=state.GENERATION_PREFIX, dir=cache))
    write_tree(root / 'docs', {p.name: p.read_text(encoding='utf-8') for p in folder.iterdir()})
    state.fetch_record_in(root).write_text(json.dumps({'fetched_at': '2026-10-04T12:00:00+00:00',
                                                       'changelog_head': head}) + '\n')
    if not legacy:
        temp = cache / '.latest-primed'
        temp.symlink_to(root.name)
        os.replace(temp, link)
