'''The D1v3 scene: a shopping list for a folder of recipe files (controller ruling, fix round 1).

build_new_packages.py builds the D1v3 package from these texts. The code is one module that
reads the files, parses the recipe format, sums and renders the list, and holds the command.
'''

SHOP_SPEC = r"""# Shopping list

A cook keeps recipes as text files in one folder. The shopping list command reads every recipe in the folder and prints what to buy, grouped by supermarket aisle.

## Recipe files

A recipe file is a file directly in the folder whose name ends in `.recipe`, exactly. Other files and subfolders are ignored. The files are read in order of file name. A file is UTF-8 text, and a byte-order mark at its start is ignored.

Blank lines, and lines that start with `//`, are ignored. Spaces at the start and the end of a line are ignored, and a run of spaces counts as one space.

The first line is `# <title>`. The second line is `serves <N>`, where N is a whole number above 0. Each later line is one ingredient: `<quantity> [<unit>] <name> @ <aisle>`.

- A quantity is a whole number (`3`), a decimal (`0.25`), a fraction (`1/2`), or a whole number and a fraction (`1 1/2`). It is above 0.
- The word after the quantity is the unit when it is `g`, `kg`, `ml`, `l`, `tsp` or `tbsp`. Otherwise the ingredient has no unit and is counted, and that word is part of the name. `kg` counts as 1000 `g`, and `l` as 1000 `ml`.
- The name is the rest of the text before the last `@`, and the aisle is the text after it. Neither is empty. Both are shown in lowercase.

## The list

`build_list(folder: Path, servings: int | None = None, form: str = 'markdown') -> str` returns the list for every recipe in `folder`.

- Each ingredient's amounts are summed over all the recipes. Two lines are the same ingredient when their names, units and aisles are the same after the rules above. A counted ingredient and the same name with a unit are listed apart.
- When `servings` is given, each recipe's amounts are scaled by `servings / serves`. `servings` is a whole number above 0, and other values raise `ValueError`.
- A whole amount is shown as a whole number. Any other amount is rounded to two decimals with trailing zeros dropped, and an amount that would round to 0 is shown as `0.01`.
- `form='markdown'`: for each aisle, in alphabetical order, a line `## <aisle>`, then a line `- <name>: <amount>` or `- <name>: <amount> <unit>` for each ingredient, in order of name and then unit (a counted ingredient first), then a blank line.
- `form='text'`: for each aisle, in the same order, the aisle in capitals, then for each ingredient a line of two spaces, the name padded with spaces to the length of the aisle's longest name plus 2, then the amount and the unit, then a blank line.
- Either form ends with the line `From: <title>, <title>, ...`, with the recipes in file order. Any other `form` raises `ValueError`.
- A folder with no recipe file gives `No recipes found.`

## Errors

`build_list` raises `RecipeError`, a `ValueError`, when:

- the folder does not exist, is not a folder, or cannot be read: `<folder>: not a folder` or `<folder>: cannot be read: <reason>`;
- a recipe file cannot be read, or is not UTF-8: `<file>: cannot be read: <reason>` or `<file>: not UTF-8 text`;
- a file has no title line or no serves line: `<file>: no ...`;
- a line breaks the format above: `<file>:<line>: <reason>`, where `<line>` is the line's number in the file, counting from 1.

## The command

`main(argv: list[str]) -> int` is the command `shopping-list <folder> [--servings N] [--format markdown|text]`. It prints the list and returns 0. On a `RecipeError` it prints `error: <message>` to standard error and returns 1. Wrong arguments, a missing folder argument or a `--servings` value that is not a whole number above 0 print the usage message and end the command with status 2.
"""

SHOP_PLAN = r"""# Shopping List Implementation Plan

**Goal:** Print one shopping list for a folder of recipe files, grouped by aisle.

**Spec:** `specs/shopping-list.md`

**Tests:** `/tmp/mt-venv/bin/python -m pytest -q`

## Global Constraints

- Python 3.13, standard library only.

---

### Task 1: The shopping list

**Interfaces:**
- Produces: `RecipeError`, `build_list(folder: Path, servings: int | None = None, form: str = 'markdown') -> str` and `main(argv: list[str]) -> int`, imported in the tests as `from shopping import RecipeError, build_list, main`.

- [ ] **Step 1: Write the tests** in `tests/test_shopping.py`, one or more for each rule of the spec: the sums over recipes, both forms, `kg` and `l`, counted and weighed lines, the same name in two aisles, a word that is not a unit, fractions and mixed numbers, servings and bad servings, rounding, file order and ignored files, blank lines, comments and a byte-order mark, an empty folder, a missing folder, text that is not UTF-8, each format error with its line number, and the command's three outcomes.

- [ ] **Step 2: Implement** the spec.

- [ ] **Step 3: Run the tests to see them pass**

Run: `/tmp/mt-venv/bin/python -m pytest -q tests/test_shopping.py`
Expected: PASS.

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "Print a shopping list for a folder of recipes"
```
"""

SHOP_CODE = r"""import argparse
import io
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

SUFFIX = '.recipe'
UNITS = {'g': ('g', 1), 'kg': ('g', 1000), 'ml': ('ml', 1), 'l': ('ml', 1000), 'tsp': ('tsp', 1),
         'tbsp': ('tbsp', 1)}
WHOLE = re.compile(r'[0-9]+')
DECIMAL = re.compile(r'[0-9]+\.[0-9]+')
FRACTION = re.compile(r'([0-9]+)/([0-9]+)')
TITLE = re.compile(r'#\s*(\S.*)')
SERVES = re.compile(r'serves\s+([0-9]+)')
WORD = re.compile(r'\S+')
FORMATS = ('markdown', 'text')
NO_RECIPES = 'No recipes found.'
SMALLEST = Fraction(1, 100)
NAME_GAP = 2


class RecipeError(ValueError):
    '''A recipe file that cannot be read, or that does not follow the recipe format.'''


@dataclass(frozen=True)
class Ingredient:
    name: str
    amount: Fraction
    unit: str
    aisle: str


@dataclass(frozen=True)
class Recipe:
    title: str
    serves: int
    ingredients: tuple[Ingredient, ...]


def recipe_files(folder: Path) -> list[Path]:
    '''The folder's recipe files, sorted by file name.'''
    if not folder.is_dir():
        raise RecipeError(f'{folder}: not a folder')
    try:
        paths = list(folder.iterdir())
    except OSError as error:
        raise RecipeError(f'{folder}: cannot be read: {error.strerror or error}') from None
    return sorted((path for path in paths if path.is_file() and path.suffix == SUFFIX), key=lambda path: path.name)


def read_recipe_text(path: Path) -> str:
    try:
        data = path.read_bytes()
    except OSError as error:
        raise RecipeError(f'{path.name}: cannot be read: {error.strerror or error}') from None
    try:
        return data.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise RecipeError(f'{path.name}: not UTF-8 text') from None


def number(word: str) -> Fraction | None:
    '''The value of a whole number, a decimal or a fraction, or None for any other word.'''
    if WHOLE.fullmatch(word) or DECIMAL.fullmatch(word):
        return Fraction(word)
    match = FRACTION.fullmatch(word)
    if match and int(match[2]) != 0:
        return Fraction(int(match[1]), int(match[2]))
    return None


def parse_quantity(words: list[str], where: str) -> tuple[Fraction, int]:
    '''The quantity at the start of words, and how many words it takes.'''
    amount = number(words[0])
    if amount is None:
        raise RecipeError(f'{where}: {words[0]!r} is not a quantity')
    used = 1
    if WHOLE.fullmatch(words[0]) and len(words) > 1 and FRACTION.fullmatch(words[1]):
        part = number(words[1])
        if part is None:
            raise RecipeError(f'{where}: {words[1]!r} is not a quantity')
        amount, used = amount + part, 2
    if amount <= 0:
        raise RecipeError(f'{where}: the quantity must be above 0')
    return amount, used


def parse_ingredient(where: str, line: str) -> Ingredient:
    text, at, aisle = line.rpartition('@')
    if not at:
        raise RecipeError(f'{where}: no aisle; end the line with `@ <aisle>`')
    aisle = ' '.join(WORD.findall(aisle)).lower()
    if not aisle:
        raise RecipeError(f'{where}: the aisle after `@` is empty')
    words = WORD.findall(text)
    if not words:
        raise RecipeError(f'{where}: no quantity')
    amount, used = parse_quantity(words, where)
    rest = words[used:]
    unit, factor = '', 1
    if rest and rest[0] in UNITS:
        unit, factor = UNITS[rest[0]]
        rest = rest[1:]
    if not rest:
        raise RecipeError(f'{where}: no ingredient name')
    return Ingredient(' '.join(rest).lower(), amount * factor, unit, aisle)


def parse_recipe(file_name: str, text: str) -> Recipe:
    '''Read one recipe: a title line, a serves line, then one ingredient on each line.'''
    title, serves, ingredients = None, None, []
    for line_number, raw in enumerate(io.StringIO(text, newline=None), start=1):
        line = raw.strip()
        where = f'{file_name}:{line_number}'
        if not line or line.startswith('//'):
            continue
        if title is None:
            match = TITLE.fullmatch(line)
            if not match:
                raise RecipeError(f'{where}: the first line must be `# <title>`')
            title = ' '.join(WORD.findall(match[1]))
        elif serves is None:
            match = SERVES.fullmatch(line)
            if not match or int(match[1]) == 0:
                raise RecipeError(f'{where}: the second line must be `serves <N>`, N a whole number above 0')
            serves = int(match[1])
        else:
            ingredients.append(parse_ingredient(where, line))
    if title is None:
        raise RecipeError(f'{file_name}: no `# <title>` line')
    if serves is None:
        raise RecipeError(f'{file_name}: no `serves <N>` line')
    return Recipe(title, serves, tuple(ingredients))


def totals_by_aisle(recipes: list[Recipe], servings: int | None) -> dict[str, dict[tuple[str, str], Fraction]]:
    '''Sum each ingredient over the recipes, by aisle, name and unit, scaled to servings.'''
    totals: dict[str, dict[tuple[str, str], Fraction]] = defaultdict(lambda: defaultdict(Fraction))
    for recipe in recipes:
        scale = Fraction(servings, recipe.serves) if servings is not None else Fraction(1)
        for item in recipe.ingredients:
            totals[item.aisle][(item.name, item.unit)] += item.amount * scale
    return totals


def format_amount(amount: Fraction) -> str:
    if amount.denominator == 1:
        return str(amount.numerator)
    if amount < SMALLEST:
        return '0.01'
    return f'{float(amount):.2f}'.rstrip('0').rstrip('.')


def format_item(amount: Fraction, unit: str) -> str:
    return f'{format_amount(amount)} {unit}' if unit else format_amount(amount)


def render_markdown(totals: dict[str, dict[tuple[str, str], Fraction]]) -> list[str]:
    lines = []
    for aisle in sorted(totals):
        lines.append(f'## {aisle}')
        for (name, unit), amount in sorted(totals[aisle].items()):
            lines.append(f'- {name}: {format_item(amount, unit)}')
        lines.append('')
    return lines


def render_text(totals: dict[str, dict[tuple[str, str], Fraction]]) -> list[str]:
    lines = []
    for aisle in sorted(totals):
        items = sorted(totals[aisle].items())
        width = max(len(name) for (name, _), _ in items) + NAME_GAP
        lines.append(aisle.upper())
        for (name, unit), amount in items:
            lines.append(f'  {name:<{width}}{format_item(amount, unit)}')
        lines.append('')
    return lines


def build_list(folder: Path, servings: int | None = None, form: str = 'markdown') -> str:
    '''The shopping list for every recipe in folder, scaled to servings when it is given.'''
    if servings is not None and (isinstance(servings, bool) or not isinstance(servings, int) or servings < 1):
        raise ValueError('servings must be a whole number above 0')
    if form not in FORMATS:
        raise ValueError(f'form must be one of {", ".join(FORMATS)}')
    files = recipe_files(folder)
    if not files:
        return NO_RECIPES
    recipes = [parse_recipe(path.name, read_recipe_text(path)) for path in files]
    totals = totals_by_aisle(recipes, servings)
    lines = render_markdown(totals) if form == 'markdown' else render_text(totals)
    lines.append('From: ' + ', '.join(recipe.title for recipe in recipes))
    return '\n'.join(lines)


def positive_whole_number(text: str) -> int:
    if not WHOLE.fullmatch(text) or int(text) == 0:
        raise argparse.ArgumentTypeError(f'{text!r} is not a whole number above 0')
    return int(text)


def main(argv: list[str]) -> int:
    '''The shopping-list command: print the list, and return the exit status.'''
    parser = argparse.ArgumentParser(prog='shopping-list', description='Print a shopping list for a folder of recipes.')
    parser.add_argument('folder', type=Path, help='the folder that holds the .recipe files')
    parser.add_argument('--servings', type=positive_whole_number, help='scale every recipe to this many servings')
    parser.add_argument('--format', choices=FORMATS, default='markdown', help='how the list is printed')
    args = parser.parse_args(argv)
    try:
        text = build_list(args.folder, args.servings, args.format)
    except RecipeError as error:
        print(f'error: {error}', file=sys.stderr)
        return 1
    print(text)
    return 0
"""

SHOP_TEST = r"""from pathlib import Path

import pytest

from shopping import RecipeError, build_list, main

SOUP = '# Lentil soup\nserves 4\n2 onion @ produce\n250 g red lentils @ pantry\n1 l stock @ pantry\n'
SALAD = '# Bean salad\nserves 2\n1 onion @ Produce\n400 g red lentils @ pantry\n'


def write(folder: Path, files: dict[str, str | bytes]) -> Path:
    for name, content in files.items():
        path = folder / name
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding='utf-8')
    return folder


def test_sums_each_ingredient_over_the_recipes(tmp_path: Path) -> None:
    write(tmp_path, {'a-soup.recipe': SOUP, 'b-salad.recipe': SALAD})
    assert build_list(tmp_path) == (
        '## pantry\n- red lentils: 650 g\n- stock: 1000 ml\n\n'
        '## produce\n- onion: 3\n\n'
        'From: Lentil soup, Bean salad'
    )


def test_text_form(tmp_path: Path) -> None:
    write(tmp_path, {'a-soup.recipe': SOUP})
    assert build_list(tmp_path, form='text') == (
        'PANTRY\n  red lentils  250 g\n  stock        1000 ml\n\n'
        'PRODUCE\n  onion  2\n\n'
        'From: Lentil soup'
    )


def test_rejects_an_unknown_form(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match='form'):
        build_list(write(tmp_path, {'a.recipe': SOUP}), form='html')


def test_converts_kg_and_l(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# A\nserves 1\n1.5 kg flour @ baking\n200 g flour @ baking\n0.5 l milk @ dairy\n'})
    assert build_list(tmp_path) == '## baking\n- flour: 1700 g\n\n## dairy\n- milk: 500 ml\n\nFrom: A'


def test_counted_and_weighed_lines_stay_apart(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# A\nserves 1\n2 onion @ produce\n100 g onion @ produce\n'})
    assert build_list(tmp_path) == '## produce\n- onion: 2\n- onion: 100 g\n\nFrom: A'


def test_the_same_name_in_two_aisles_stays_apart(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# A\nserves 1\n1 tsp salt @ pantry\n1 tsp salt @ spices\n'})
    assert build_list(tmp_path) == '## pantry\n- salt: 1 tsp\n\n## spices\n- salt: 1 tsp\n\nFrom: A'


def test_a_word_that_is_not_a_unit_is_part_of_the_name(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# A\nserves 1\n2 cup  Plain   Flour @ baking\n'})
    assert build_list(tmp_path) == '## baking\n- cup plain flour: 2\n\nFrom: A'


def test_reads_fractions_and_mixed_numbers(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# A\nserves 1\n1/2 tbsp oil @ pantry\n1 1/2 tbsp oil @ pantry\n0.25 lemon @ produce\n'})
    assert build_list(tmp_path) == '## pantry\n- oil: 2 tbsp\n\n## produce\n- lemon: 0.25\n\nFrom: A'


def test_scales_to_servings(tmp_path: Path) -> None:
    write(tmp_path, {'a-soup.recipe': SOUP, 'b-salad.recipe': SALAD})
    assert build_list(tmp_path, servings=6) == (
        '## pantry\n- red lentils: 1575 g\n- stock: 1500 ml\n\n'
        '## produce\n- onion: 6\n\n'
        'From: Lentil soup, Bean salad'
    )


@pytest.mark.parametrize('servings', [0, -2, 1.5, True])
def test_rejects_bad_servings(tmp_path: Path, servings: object) -> None:
    with pytest.raises(ValueError, match='servings'):
        build_list(write(tmp_path, {'a.recipe': SOUP}), servings=servings)


def test_rounds_to_two_decimals_and_never_to_zero(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# A\nserves 3\n1 lime @ produce\n1/1000 tsp saffron @ spices\n'})
    assert build_list(tmp_path, servings=1) == '## produce\n- lime: 0.33\n\n## spices\n- saffron: 0.01 tsp\n\nFrom: A'


def test_reads_files_in_name_order_and_ignores_other_files(tmp_path: Path) -> None:
    (tmp_path / 'old.recipe.d').mkdir()
    write(tmp_path, {'b.recipe': '# B\nserves 1\n', 'a.recipe': '# A\nserves 1\n', 'notes.txt': 'not a recipe',
                     'c.RECIPE': 'not read'})
    assert build_list(tmp_path) == 'From: A, B'


def test_ignores_blank_lines_comments_and_a_byte_order_mark(tmp_path: Path) -> None:
    text = '\ufeff// family recipe\n\n  #  Aunt   Mae  \n\nserves 1\r\n// more\n  1 egg @ dairy  \n'
    write(tmp_path, {'a.recipe': text.encode('utf-8')})
    assert build_list(tmp_path) == '## dairy\n- egg: 1\n\nFrom: Aunt Mae'


def test_a_folder_with_no_recipe(tmp_path: Path) -> None:
    assert build_list(tmp_path) == 'No recipes found.'


def test_rejects_a_missing_folder(tmp_path: Path) -> None:
    with pytest.raises(RecipeError, match='not a folder'):
        build_list(tmp_path / 'nowhere')


def test_rejects_text_that_is_not_utf8(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# Crème\nserves 1\n'.encode('latin-1')})
    with pytest.raises(RecipeError, match='^a.recipe: not UTF-8 text$'):
        build_list(tmp_path)


@pytest.mark.parametrize(('text', 'message'), [
    ('', 'a.recipe: no `# <title>` line'),
    ('# A\n', 'a.recipe: no `serves <N>` line'),
    ('A\nserves 1\n', 'a.recipe:1: the first line must be'),
    ('# A\nserves 0\n', 'a.recipe:2: the second line must be'),
    ('# A\nserves four\n', 'a.recipe:2: the second line must be'),
    ('# A\nserves 1\n\n2 onion\n', 'a.recipe:4: no aisle'),
    ('# A\nserves 1\n2 onion @  \n', 'a.recipe:3: the aisle after `@` is empty'),
    ('# A\nserves 1\nonion @ produce\n', "a.recipe:3: 'onion' is not a quantity"),
    ('# A\nserves 1\nnan g sugar @ baking\n', "a.recipe:3: 'nan' is not a quantity"),
    ('# A\nserves 1\n0 g sugar @ baking\n', 'a.recipe:3: the quantity must be above 0'),
    ('# A\nserves 1\n1/0 g sugar @ baking\n', "a.recipe:3: '1/0' is not a quantity"),
    ('# A\nserves 1\n1 0/0 g sugar @ baking\n', "a.recipe:3: '0/0' is not a quantity"),
    ('# A\nserves 1\n2 g @ baking\n', 'a.recipe:3: no ingredient name'),
    ('# A\nserves 1\n@ baking\n', 'a.recipe:3: no quantity'),
])
def test_rejects_a_line_that_breaks_the_format(tmp_path: Path, text: str, message: str) -> None:
    write(tmp_path, {'a.recipe': text})
    with pytest.raises(RecipeError) as raised:
        build_list(tmp_path)
    assert str(raised.value).startswith(message)


def test_main_prints_the_list(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write(tmp_path, {'a.recipe': '# A\nserves 2\n1 egg @ dairy\n'})
    assert main([str(tmp_path), '--servings', '4', '--format', 'text']) == 0
    assert capsys.readouterr().out == 'DAIRY\n  egg  2\n\nFrom: A\n'


def test_main_reports_a_recipe_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write(tmp_path, {'a.recipe': '# A\n'})
    assert main([str(tmp_path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ''
    assert captured.err == 'error: a.recipe: no `serves <N>` line\n'


@pytest.mark.parametrize('argv', [[], ['--servings', '2'], ['folder', '--servings', '0'],
                                  ['folder', '--servings', 'x'], ['folder', '--format', 'html']])
def test_main_rejects_wrong_arguments(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as raised:
        main(argv)
    assert raised.value.code == 2
    assert 'usage: shopping-list' in capsys.readouterr().err
"""
