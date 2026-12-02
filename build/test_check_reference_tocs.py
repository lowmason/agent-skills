'''Tests for check_reference_tocs.py, the references/ table-of-contents lint.'''
from pathlib import Path

import pytest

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


def add_contents(text: str, *bullets: str) -> str:
    '''`text` with a `## Contents` block of the given bullet lines before its first `## ` heading.'''
    head, _, rest = text.partition('\n## ')
    return f'{head}\n## Contents\n' + ''.join(f'{bullet}\n' for bullet in bullets) + f'\n## {rest}'


def test_only_two_hash_headings_count():
    text = '# H1\n## A\n### B\n#### C\n##D\n#  E\n## F  \nbody\n'
    assert crt.headings(text) == ['A', 'F']


def test_contents_is_not_counted_as_a_heading_to_list():
    text = add_contents(doc(101, ['One']), '- One')
    assert crt.headings(text) == ['Contents', 'One']
    assert not crt.needs_toc(text)
    assert crt.needs_toc(add_contents(doc(101, ['One', 'Two']), '- One', '- Two'))


def test_line_count_is_the_lines_on_disk(tmp_path):
    long_no_newline = doc(101, ['One', 'Two']).rstrip('\n')
    short_no_newline = doc(100, ['One', 'Two']).rstrip('\n')
    assert crt.needs_toc(long_no_newline)
    assert not crt.needs_toc(short_no_newline)
    write_tree(tmp_path, {f'{FIX}/long.md': long_no_newline, f'{FIX}/short.md': short_no_newline})
    assert [v.split(':')[0] for v in crt.violations(tmp_path)] == [f'{FIX}/long.md']


def test_only_markdown_files_under_references_are_scanned(tmp_path):
    long = doc(101, ['One', 'Two'])
    write_tree(tmp_path, {
        'skills/a/SKILL.md': long,
        'skills/a/notes/x.md': long,
        'skills/a/references/x.txt': long,
        'references/x.md': long,
        f'{FIX}/x.md': long,
    })
    assert [v.split(':')[0] for v in crt.violations(tmp_path)] == [f'{FIX}/x.md']


def test_a_contents_after_the_first_heading_does_not_count(tmp_path):
    text = doc(101, ['One', 'Two']) + '\n## Contents\n- One\n- Two\n'
    assert crt.toc_entries(text) is None
    write_tree(tmp_path, {f'{FIX}/late.md': text})
    assert crt.violations(tmp_path) == [
        f'{FIX}/late.md: 105 lines and 2 ## headings; add a ## Contents list '
        '(run build/check_reference_tocs.py --write)']
    assert crt.toc_entries(crt.render_toc(text)) == ['One', 'Two']


def test_write_replaces_a_late_contents_and_keeps_only_one():
    intro = '# Title\n\nIntro.\n\n'
    late = '## Contents\n- One\n- Stale\n\n'
    text = intro + '## One\nBody.\n\n' + late + '## Two\nBody.\n' + 'filler\n' * 100
    fixed = crt.render_toc(text)
    assert crt.headings(fixed).count('Contents') == 1
    assert fixed == (intro + '## Contents\n- One\n- Two\n\n## One\nBody.\n\n## Two\nBody.\n'
                     + 'filler\n' * 100)
    assert crt.render_toc(fixed) == fixed


MATCHING_FORMS = {
    'tight': '## Contents\n- A\n- B\n\n',
    'blank line after the heading': '## Contents\n\n- A\n- B\n\n',
    'indented sub-bullets': '## Contents\n\n- A\n  - sub one\n  - sub two\n- B\n  - sub three\n\n',
}


def test_a_matching_contents_passes_in_every_form_and_is_left_alone(tmp_path):
    # Body bullets after the next heading must not be read as Contents entries.
    for form, block in MATCHING_FORMS.items():
        text = ('# Title\n\n' + block + '## A\n- body one\n- body two\n\n## B\n- body three\n'
                + 'filler\n' * 100)
        assert crt.toc_entries(text) == ['A', 'B'], form
        assert crt.render_toc(text) == text, form
        write_tree(tmp_path, {f'{FIX}/{form.replace(" ", "-")}.md': text})
    assert crt.violations(tmp_path) == []


def test_toc_entries_is_none_without_a_leading_contents():
    assert crt.toc_entries('# T\n\n## A\n- x\n') is None
    assert crt.toc_entries('no headings\n- x\n') is None
    assert crt.toc_entries('') is None


@pytest.mark.parametrize('bullets, message', [
    (['C', 'B', 'A'], "entry 1 is 'C', expected 'A'"),
    (['A', 'B'], "entry 3 is missing, expected 'C'"),
    (['A', 'B', 'C', 'D'], "entry 4 is 'D', which matches no ## heading"),
    (['a', 'B', 'C'], "entry 1 is 'a', expected 'A'"),
])
def test_contents_must_list_the_headings_in_order_and_text_for_text(tmp_path, bullets, message):
    text = add_contents(doc(101, ['A', 'B', 'C']), *(f'- {b}' for b in bullets))
    write_tree(tmp_path, {f'{FIX}/d.md': text})
    assert crt.violations(tmp_path) == [
        f'{FIX}/d.md: ## Contents {message} (run build/check_reference_tocs.py --write)']


def test_write_refreshes_a_drifted_block_and_keeps_the_rest(tmp_path):
    intro = '# Title\n\n> ⚠️ Banner.\n\nIntro.\n\n'
    rest = '## A\nBody.\n\n## B\nBody.\n\n## C\nBody.\n\n' + 'filler\n' * 100
    text = intro + '## Contents\n- A\n- C\n\n' + rest
    fixed = crt.render_toc(text)
    assert fixed == intro + '## Contents\n- A\n- B\n- C\n\n' + rest
    assert crt.render_toc(fixed) == fixed


def test_write_puts_the_block_before_the_first_real_heading():
    fenced = '```markdown\n## Contents\n- sample\n\n## A template heading\n```\n'
    for lead in ('', '# Title\n\n', 'Glued intro line.\n', fenced):
        text = lead + '## A\nBody.\n\n## B\nBody.\n' + 'filler\n' * 100
        out = crt.render_toc(text)
        sep = '\n' if lead.strip() and not lead.endswith('\n\n') else ''
        assert out == lead + sep + '## Contents\n- A\n- B\n\n' + text[len(lead):], repr(lead)
        assert crt.toc_entries(out) == ['A', 'B']
        assert crt.render_toc(out) == out


def test_write_leaves_a_file_with_no_headings_alone():
    for text in ('', 'Just prose.\n', '# Title only\n', '## Contents\n- x\n'):
        assert crt.render_toc(text) == text


def test_main_reports_each_failing_file_and_exits_1(tmp_path, capsys):
    long = doc(101, ['One', 'Two'])
    write_tree(tmp_path, {
        f'{FIX}/a.md': long,
        'skills/b/references/b.md': long,
        f'{FIX}/ok.md': doc(100, ['One', 'Two']),
    })
    assert crt.main([], root=tmp_path) == 1
    assert capsys.readouterr().out.splitlines() == [
        f'{FIX}/a.md: 101 lines and 2 ## headings; add a ## Contents list '
        '(run build/check_reference_tocs.py --write)',
        'skills/b/references/b.md: 101 lines and 2 ## headings; add a ## Contents list '
        '(run build/check_reference_tocs.py --write)']
    assert (tmp_path / FIX / 'a.md').read_text(encoding='utf-8') == long  # the check never writes


def test_main_exits_0_and_prints_nothing_on_a_clean_tree(tmp_path, capsys):
    write_tree(tmp_path, {f'{FIX}/ok.md': doc(100, ['One', 'Two'])})
    assert crt.main([], root=tmp_path) == 0
    assert capsys.readouterr().out == ''


def test_main_write_rewrites_only_the_failing_files(tmp_path, capsys):
    fine = add_contents(doc(101, ['One', 'Two']), '- One', '- Two')
    short = doc(10, ['One', 'Two'])
    write_tree(tmp_path, {
        f'{FIX}/missing.md': doc(101, ['One', 'Two']),
        f'{FIX}/drift.md': add_contents(doc(101, ['One', 'Two']), '- One'),
        f'{FIX}/fine.md': fine,
        f'{FIX}/short.md': short,
    })
    assert crt.main(['--write'], root=tmp_path) == 0
    assert capsys.readouterr().out.splitlines() == [f'wrote {FIX}/drift.md', f'wrote {FIX}/missing.md']
    assert (tmp_path / FIX / 'fine.md').read_text(encoding='utf-8') == fine
    assert (tmp_path / FIX / 'short.md').read_text(encoding='utf-8') == short
    for name in ('missing', 'drift'):
        assert crt.toc_entries((tmp_path / FIX / f'{name}.md').read_text(encoding='utf-8')) == ['One', 'Two']
    assert crt.main([], root=tmp_path) == 0
    assert crt.main(['--write'], root=tmp_path) == 0
    assert capsys.readouterr().out == ''


def test_a_non_utf8_file_is_named_and_fails(tmp_path, capsys):
    (tmp_path / FIX).mkdir(parents=True)
    (tmp_path / FIX / 'bad.md').write_bytes(b'caf\xe9\n')
    assert crt.main([], root=tmp_path) == 1
    assert capsys.readouterr().out == f'{FIX}/bad.md: is not valid UTF-8 (UnicodeDecodeError)\n'


def test_write_names_a_non_utf8_file_and_fails(tmp_path, capsys):
    write_tree(tmp_path, {f'{FIX}/long.md': doc(120, ['A', 'B'])})
    (tmp_path / FIX / 'bad.md').write_bytes(b'caf\xe9\n')
    assert crt.main(['--write'], root=tmp_path) == 1
    out = capsys.readouterr().out
    assert f'{FIX}/bad.md: is not valid UTF-8 (UnicodeDecodeError)' in out
    assert f'wrote {FIX}/long.md' in out
    assert crt.main([], root=tmp_path) == 1  # bad.md still fails; long.md is fixed
