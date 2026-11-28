'''Tests for check_reference_tocs.py, the references/ table-of-contents lint.'''
from pathlib import Path

import check_reference_tocs as crt

FIX = 'skills/a/references'


def write_tree(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


def doc(total: int, headings: list[str]) -> str:
    '''A file of exactly `total` lines (trailing newline included): an H1, then each
    `## ` heading with one body line, then filler.'''
    lines = ['# Title']
    for heading in headings:
        lines += ['', f'## {heading}', 'Body.']
    lines += ['filler'] * (total - len(lines))
    assert len(lines) == total
    return '\n'.join(lines) + '\n'


def test_short_file_needs_no_toc(tmp_path):
    text = doc(100, ['One', 'Two', 'Three'])
    assert len(text.splitlines()) == 100
    assert not crt.needs_toc(text)
    write_tree(tmp_path, {f'{FIX}/short.md': text})
    assert crt.violations(tmp_path) == []


def test_long_file_without_contents_is_reported(tmp_path):
    text = doc(101, ['One', 'Two'])
    assert crt.needs_toc(text)
    write_tree(tmp_path, {f'{FIX}/long.md': text})
    assert crt.violations(tmp_path) == [
        f'{FIX}/long.md: 101 lines and 2 ## headings; add a ## Contents list '
        '(run build/check_reference_tocs.py --write)']


def test_a_drifted_contents_is_reported(tmp_path):
    # Headings A, B, C against bullets A, C: the first mismatch is entry 2, the last is entry 3.
    body = doc(101, ['A', 'B', 'C'])
    text = body.replace('\n## A\n', '\n## Contents\n- A\n- C\n\n## A\n', 1)
    write_tree(tmp_path, {f'{FIX}/drift.md': text})
    assert crt.violations(tmp_path) == [
        f"{FIX}/drift.md: ## Contents entry 2 is 'C', expected 'B' "
        '(run build/check_reference_tocs.py --write)']


def test_headings_inside_fences_are_not_counted(tmp_path):
    fenced = ('```bash\n## a shell comment\n```\n'
              '````markdown\n## template heading\n```python\n## nested\n```\n````\n'
              '~~~\n## tilde fenced\n~~~\n')
    text = '# Title\n\n## Real\nBody.\n\n' + fenced + 'filler\n' * 100
    assert crt.headings(text) == ['Real']
    assert not crt.needs_toc(text)  # one heading outside fences, however long the file
    write_tree(tmp_path, {f'{FIX}/fenced.md': text})
    assert crt.violations(tmp_path) == []
    two = text.replace('filler\n', '## Second\nfiller\n', 1)
    assert crt.render_toc(two).count('- ') == 2
    assert '- a shell comment' not in crt.render_toc(two)
    assert '- template heading' not in crt.render_toc(two)
    assert crt.toc_entries(crt.render_toc(two)) == ['Real', 'Second']


def test_write_is_idempotent_and_keeps_the_intro(tmp_path):
    intro = '# Title\n\n> ⚠️ Banner text.\n\nAn intro paragraph.\n\n'
    text = intro + '## One\nBody.\n\n## Two\nBody.\n\n' + 'filler\n' * 100
    once = crt.render_toc(text)
    assert once == intro + '## Contents\n- One\n- Two\n\n## One\nBody.\n\n## Two\nBody.\n\n' + 'filler\n' * 100
    assert crt.render_toc(once) == once
    write_tree(tmp_path, {f'{FIX}/intro.md': once})
    assert crt.violations(tmp_path) == []


def test_nested_references_are_scanned(tmp_path):
    write_tree(tmp_path, {
        f'{FIX}/families/x.md': doc(101, ['One', 'Two']),
        f'{FIX}/families/deeper/y.md': doc(101, ['One', 'Two']),
    })
    assert [v.split(':')[0] for v in crt.violations(tmp_path)] == [
        f'{FIX}/families/deeper/y.md', f'{FIX}/families/x.md']
