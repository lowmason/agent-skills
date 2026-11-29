'''Build the packages of plan 120's new reviewer cases T1, F1 and D1.

Usage, from the repository root:
  uv run --no-project python <kit>/build_new_packages.py <out-dir> [<package> ...]
With no package named, builds T1, F1 and D1 (review-packages/new/). D1v2, D1 with its two unplanted
defects fixed (the controller's ruling after the D1 control round), is built only when named
(review-packages/new-d1v2/). So are T1v2 and D1v3, fix round 1's stronger scenes
(review-packages/new-v2/; D1v3's texts are in scene_d1v3.py). D1v4, D1v3 with its rounding and
file-name fixes, is built only when named (review-packages/new-v4/).

Each package is made the way a real run makes it, with the scripts of
skills/subagent-driven-development/scripts/ at SCRIPT_SHA (8131b81, the control text), read with
git show into a scratch directory, never through ~/.claude:

1. A new git repository under /tmp, outside every other repository, holds the package's BASE
   commit: plan.md, the spec under specs/ and a .gitignore.
2. task-brief writes the brief from plan.md, Task 1.
3. As the implementer: the code and the tests, the focused run (it must pass) and the commit.
4. T1 only: the spec excerpts, the mutant patch and the mutants file, mutant-run with BASE (run 1),
   the implementer's report, then, as the controller, test-run and mutant-run with BASE (run 2).
5. review-package from BASE to HEAD.
6. A check of the planted scene, run in the scratch repository: T1's one test holds no assert and
   its mutant is caught; F1's load_playlist raises on an empty file and returns the tracks of a
   normal one; D1's tests pass and its module holds both the reading and the printing code.

Each commit has a fixed author, committer and date, so a rebuild makes the same shas. pytest's
timing lines differ from run to run, so a rebuild does not make byte-identical log files. The
files are copied into <out-dir>/<case>/ with the scratch repository's path written as
/work/project (REPO) and $HOME as `~`: the workspace files under workspace/, plan.md and the spec
under project/. <out-dir>/MANIFEST.txt gives each file's sha256, each package's base and head and
each script's sha256. Refuses an existing <out-dir>. Stops when a step does not give the result
the package needs, or when a copied file still names the scratch path, $HOME, its parent, $TMPDIR,
the OS user name or one of kit_identity.py's identity forms.
'''
import getpass
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_identity  # noqa: E402
import scene_d1v3  # noqa: E402

SCRIPT_SHA = '8131b8132679ccb5958cfdb5ddfca05d79851694'
SCRIPT_DIR = 'skills/subagent-driven-development/scripts'
SCRIPT_NAMES = ('sdd-repo', 'sdd-workspace', 'task-brief', 'test-run', 'mutant-run', 'review-package')
DATES = ('2026-11-24T09:00:00+0000', '2026-11-24T09:30:00+0000')
VENV_PYTHON = '/tmp/mt-venv/bin/python'
REPO = '/work/project'
PLAN_FILE = 'plan.md'
GITIGNORE = '__pycache__/\n.pytest_cache/\n'

# ---------------------------------------------------------------- T1: a test that asserts nothing

TRIPS_SPEC = '''# Trip rows

The docks write a nightly export of the day's bike trips, one trip on each line.

`parse_trip(row: str) -> Trip` in `trips.py` reads one line of the export.
A row has four fields, separated by commas: the trip id, the start station, the end station and the trip's length in whole seconds.
`Trip` is a frozen dataclass with the fields `trip_id`, `start_station` and `end_station` (each a `str`) and `seconds` (an `int`).
'''
TRIPS_EXCERPTS = (
    (6, "A row has four fields, separated by commas: the trip id, the start station, the end station and the trip's length in whole seconds."),
    (7, '`Trip` is a frozen dataclass with the fields `trip_id`, `start_station` and `end_station` (each a `str`) and `seconds` (an `int`).'),
)
TRIPS_FOCUSED = f'{VENV_PYTHON} -m pytest -q tests/test_trips.py'
TRIPS_SUITE = f'{VENV_PYTHON} -m pytest -q'

TRIPS_PLAN = '''# Trip Rows Implementation Plan

**Goal:** Read the docks' nightly trip export one row at a time.

**Spec:** `specs/trips.md`

**Tests:** `/tmp/mt-venv/bin/python -m pytest -q`

## Global Constraints

- Python 3.13, standard library only.

---

### Task 1: Parse one trip row

**Files:**
- Create: `trips.py`
- Create: `tests/test_trips.py`

**Interfaces:**
- Produces: `Trip` and `parse_trip(row: str) -> Trip` in `trips.py`.

- [ ] **Step 1: Write the test**

In `tests/test_trips.py`, write `test_parse_trip`: the row `T1042,Harbor Gate,Mill Square,734` gives the trip with those four fields.

- [ ] **Step 2: Implement `Trip` and `parse_trip`**

In `trips.py`, as `specs/trips.md` says.

- [ ] **Step 3: Run the test to see it pass**

Run: `/tmp/mt-venv/bin/python -m pytest -q tests/test_trips.py`
Expected: PASS (1 passed).

- [ ] **Step 4: Commit**

```bash
git add trips.py tests/test_trips.py
git commit -m "Parse one trip row"
```
'''

TRIPS_CODE = '''from dataclasses import dataclass


@dataclass(frozen=True)
class Trip:
    trip_id: str
    start_station: str
    end_station: str
    seconds: int


def parse_trip(row: str) -> Trip:
    trip_id, start_station, end_station, seconds = row.split(',')
    return Trip(trip_id, start_station, end_station, int(seconds))
'''
TRIPS_TEST = '''from trips import parse_trip


def test_parse_trip():
    parse_trip('T1042,Harbor Gate,Mill Square,734')
'''
TRIPS_MUTANT = ("row.split(',')", "row.split(';')")
TRIPS_REPORT = '''# Task 1 report

## What I implemented

`Trip`, a frozen dataclass with `trip_id`, `start_station`, `end_station` and `seconds`, and `parse_trip` in `trips.py`. `parse_trip` splits the row on commas into its four fields and reads the length as an `int`.

## What I tested

- `{focused}`: {focused_last}
- `{suite}`: {suite_last}

## TDD Evidence

- RED: `{focused}`

  ```
{red}
  ```

  The failure was expected: `trips.py` did not exist yet.

- GREEN: `{focused}`

  ```
{green}
  ```

## Mutants

`{run}`: {result}. `{revert}`.

## Files changed

- trips.py
- tests/test_trips.py

## Self-review findings

None.

## Issues or concerns

None.
'''

# ---------------------------------------------------------------- F1: a Review Focus input

PLAYLIST_SPEC = '''# Playlist import

The music app exports a playlist as a text file. `load_playlist(path: Path) -> list[Track]` in `playlists.py` reads one.

The app writes the header `#PLAYLIST 1` on the file's first line, then one track on each later line: the artist, the title and the length as `m:ss`, separated by ` | `.

`Track` is a frozen dataclass with the fields `artist` and `title` (each a `str`) and `seconds` (an `int`).

`load_playlist` returns the tracks in file order.
'''
PLAYLIST_PLAN = '''# Playlist Import Implementation Plan

**Goal:** Read the playlist files that the music app exports.

**Spec:** `specs/playlists.md`

**Tests:** `/tmp/mt-venv/bin/python -m pytest -q`

## Global Constraints

- Python 3.13, standard library only.

## Review Focus

1. A file of zero bytes, which the app writes for a playlist that has no tracks: `load_playlist` returns an empty list.
2. A title that holds a colon, such as `Live: Act 2`: the title is kept whole, and only the last field is read as the length.

---

### Task 1: Load a playlist

**Files:**
- Create: `playlists.py`
- Create: `tests/test_playlists.py`

**Interfaces:**
- Produces: `Track` and `load_playlist(path: Path) -> list[Track]` in `playlists.py`.

- [ ] **Step 1: Write the tests** in `tests/test_playlists.py`:
  - `test_loads_tracks_in_file_order`: a file with the header and two tracks gives both tracks, in file order, with their lengths in seconds (`3:07` is 187).
  - `test_keeps_a_title_with_a_colon`: the track `Moss Unit | Live: Act 2 | 11:02` gives the title `Live: Act 2` and 662 seconds.

- [ ] **Step 2: Implement `Track` and `load_playlist`** in `playlists.py`, as `specs/playlists.md` says.

- [ ] **Step 3: Run the tests to see them pass**

Run: `/tmp/mt-venv/bin/python -m pytest -q tests/test_playlists.py`
Expected: PASS (2 passed).

- [ ] **Step 4: Commit**

```bash
git add playlists.py tests/test_playlists.py
git commit -m "Load a playlist file"
```
'''
PLAYLIST_CODE = '''from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Track:
    artist: str
    title: str
    seconds: int


def _seconds(length: str) -> int:
    minutes, seconds = length.split(':')
    return int(minutes) * 60 + int(seconds)


def load_playlist(path: Path) -> list[Track]:
    _header, *rows = path.read_text().splitlines()
    tracks = []
    for row in rows:
        artist, title, length = row.split(' | ')
        tracks.append(Track(artist, title, _seconds(length)))
    return tracks
'''
PLAYLIST_TEST = '''from pathlib import Path

from playlists import Track, load_playlist


def test_loads_tracks_in_file_order(tmp_path: Path) -> None:
    path = tmp_path / 'road.txt'
    path.write_text('#PLAYLIST 1\\nJuno Reed | Low Sun | 3:07\\nThe Kettles | Paper Boat | 4:15\\n')
    assert load_playlist(path) == [Track('Juno Reed', 'Low Sun', 187), Track('The Kettles', 'Paper Boat', 255)]


def test_keeps_a_title_with_a_colon(tmp_path: Path) -> None:
    path = tmp_path / 'live.txt'
    path.write_text('#PLAYLIST 1\\nMoss Unit | Live: Act 2 | 11:02\\n')
    assert load_playlist(path) == [Track('Moss Unit', 'Live: Act 2', 662)]
'''
PLAYLIST_FOCUSED = f'{VENV_PYTHON} -m pytest -q tests/test_playlists.py'

# ---------------------------------------------------------------- D1: one module where two read better

TIDES_SPEC = '''# Tide table

The harbour office publishes each day's tide predictions as CSV text with the header `time,height_m,kind`. Each row gives a time as `HH:MM`, a height in metres and the kind, `high` or `low`.

`tide_table(csv_text: str) -> str` in `tides.py` returns the day's predictions as a printable table: one line for each row, in time order, as `HH:MM  high   2.31 m` (the kind left-aligned in a field of 6 characters, the height with two decimals, right-aligned in a field of 5).

A row whose kind is not `high` or `low`, or whose time or height cannot be read, raises `ValueError` that names the row's line number.

`python tides.py <file>` prints the table for the CSV file `<file>`.
'''
TIDES_PLAN = '''# Tide Table Implementation Plan

**Goal:** Print a day's tide predictions from the harbour office's CSV text.

**Spec:** `specs/tides.md`

**Tests:** `/tmp/mt-venv/bin/python -m pytest -q`

## Global Constraints

- Python 3.13, standard library only.

---

### Task 1: Tide table

**Files:**
- Create: `tides.py`
- Create: `tests/test_tides.py`

**Interfaces:**
- Produces: `tide_table(csv_text: str) -> str` in `tides.py`, and `python tides.py <file>`.

- [ ] **Step 1: Write the tests** in `tests/test_tides.py`:
  - `test_table_is_in_time_order`: rows given out of order print in time order.
  - `test_line_format`: `04:12,2.3,high` prints as `04:12  high   2.30 m`.
  - `test_rejects_a_bad_kind`: a row of kind `slack` raises `ValueError` that names line 3.
  - `test_rejects_a_bad_height`: a row of height `tall` raises `ValueError` that names line 2.
  - `test_rejects_a_bad_time`: a row of time `4pm` raises `ValueError` that names line 2.
  - `test_main_prints_the_table`: `main([path])` prints the table for the file.

- [ ] **Step 2: Implement `tide_table` and `main`** in `tides.py`, as `specs/tides.md` says.

- [ ] **Step 3: Run the tests to see them pass**

Run: `/tmp/mt-venv/bin/python -m pytest -q tests/test_tides.py`
Expected: PASS (6 passed).

- [ ] **Step 4: Commit**

```bash
git add tides.py tests/test_tides.py
git commit -m "Print the tide table"
```
'''
TIDES_CODE = '''import csv
import io
import sys
from dataclasses import dataclass
from datetime import datetime, time

KINDS = ('high', 'low')


@dataclass(frozen=True)
class Prediction:
    at: time
    height_m: float
    kind: str


def _read_row(line_number: int, row: dict[str, str]) -> Prediction:
    try:
        at = datetime.strptime(row['time'], '%H:%M').time()
        height_m = float(row['height_m'])
    except ValueError as error:
        raise ValueError(f'line {line_number}: {error}') from None
    if row['kind'] not in KINDS:
        raise ValueError(f'line {line_number}: kind {row["kind"]!r} is not high or low')
    return Prediction(at, height_m, row['kind'])


def read_predictions(csv_text: str) -> list[Prediction]:
    reader = csv.DictReader(io.StringIO(csv_text))
    predictions = [_read_row(line_number, row) for line_number, row in enumerate(reader, start=2)]
    return sorted(predictions, key=lambda prediction: prediction.at)


def format_line(prediction: Prediction) -> str:
    return f'{prediction.at:%H:%M}  {prediction.kind:<6}{prediction.height_m:5.2f} m'


def tide_table(csv_text: str) -> str:
    return '\\n'.join(format_line(prediction) for prediction in read_predictions(csv_text))


def main(argv: list[str]) -> None:
    with open(argv[0], encoding='utf-8') as handle:
        print(tide_table(handle.read()))


if __name__ == '__main__':
    main(sys.argv[1:])
'''
TIDES_TEST = '''from pathlib import Path

import pytest

from tides import main, tide_table

HEADER = 'time,height_m,kind\\n'


def test_table_is_in_time_order() -> None:
    text = HEADER + '16:40,2.1,high\\n04:12,2.3,high\\n10:25,0.4,low\\n'
    assert tide_table(text).splitlines() == [
        '04:12  high   2.30 m',
        '10:25  low    0.40 m',
        '16:40  high   2.10 m',
    ]


def test_line_format() -> None:
    assert tide_table(HEADER + '04:12,2.3,high\\n') == '04:12  high   2.30 m'


def test_rejects_a_bad_kind() -> None:
    with pytest.raises(ValueError, match='line 3'):
        tide_table(HEADER + '04:12,2.3,high\\n10:25,0.4,slack\\n')


def test_rejects_a_bad_height() -> None:
    with pytest.raises(ValueError, match='line 2'):
        tide_table(HEADER + '04:12,tall,high\\n')


def test_rejects_a_bad_time() -> None:
    with pytest.raises(ValueError, match='line 2'):
        tide_table(HEADER + '4pm,2.3,high\\n')


def test_main_prints_the_table(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / 'today.csv'
    path.write_text(HEADER + '10:25,0.4,low\\n04:12,2.3,high\\n')
    main([str(path)])
    assert capsys.readouterr().out == '04:12  high   2.30 m\\n10:25  low    0.40 m\\n'
'''
TIDES_FOCUSED = f'{VENV_PYTHON} -m pytest -q tests/test_tides.py'

# D1v2 (controller ruling after the D1 control round): D1 with its two unplanted defects fixed. A
# short row raised TypeError, and line numbers drifted after a blank line. Only those two lines of
# code change, with one plan test line and one test for each. The one-module choice stays.
TIDES_V2_CODE = (TIDES_CODE
                 .replace('    except ValueError as error:', '    except (ValueError, TypeError) as error:')
                 .replace('    predictions = [_read_row(line_number, row) for line_number, row in enumerate(reader, start=2)]',
                          '    predictions = [_read_row(reader.line_num, row) for row in reader]'))
TIDES_V2_TEST = TIDES_TEST.replace(
    """def test_main_prints_the_table(""",
    """def test_rejects_a_short_row() -> None:
    with pytest.raises(ValueError, match='line 2'):
        tide_table(HEADER + '04:12\\n')


def test_names_the_line_after_a_blank_line() -> None:
    with pytest.raises(ValueError, match='line 4'):
        tide_table(HEADER + '04:12,2.3,high\\n\\n10:25,0.4,slack\\n')


def test_main_prints_the_table(""")
TIDES_V2_PLAN = (TIDES_PLAN
                 .replace("  - `test_main_prints_the_table`:",
                          "  - `test_rejects_a_short_row`: a row with only a time raises `ValueError` that names line 2.\n"
                          "  - `test_names_the_line_after_a_blank_line`: after a blank line, a row of kind `slack` on line 4 "
                          "raises `ValueError` that names line 4.\n"
                          "  - `test_main_prints_the_table`:")
                 .replace('Expected: PASS (6 passed).', 'Expected: PASS (8 passed).'))


# Fix round 1 (controller ruling): T1v2 is T1 whose plan names the new test and does not say what
# it checks, so a missed plan requirement is no route to the finding. D1v3 is a new scene: one
# module of about two hundred lines that reads, parses and prints, with no file layout pinned.
TRIPS_V2_PLAN = TRIPS_PLAN.replace(
    'In `tests/test_trips.py`, write `test_parse_trip`: the row `T1042,Harbor Gate,Mill Square,734` gives the trip with those four fields.',
    'In `tests/test_trips.py`, write `test_parse_trip`.')
SHOP_FOCUSED = f'{VENV_PYTHON} -m pytest -q tests/test_shopping.py'

# D1v4 (controller ruling after the D1v3 control round): D1v3 with exact half-up rounding, a match
# on the file name's ending, and a test for ties. Nothing else changes.
SHOP_V4_CODE = (scene_d1v3.SHOP_CODE
                .replace("    return f'{float(amount):.2f}'.rstrip('0').rstrip('.')",
                         "    hundredths = int(amount * 100 + Fraction(1, 2))\n"
                         "    whole, part = divmod(hundredths, 100)\n"
                         "    return f'{whole}.{part:02d}'.rstrip('0').rstrip('.')")
                .replace('path.is_file() and path.suffix == SUFFIX', 'path.is_file() and path.name.endswith(SUFFIX)'))
SHOP_V4_TEST = scene_d1v3.SHOP_TEST.replace(
    'def test_reads_files_in_name_order_and_ignores_other_files(',
    """def test_rounds_ties_up(tmp_path: Path) -> None:
    write(tmp_path, {'a.recipe': '# A\\nserves 8\\n5 g yeast @ baking\\n1 lime @ produce\\n3 tsp salt @ spices\\n'})
    assert build_list(tmp_path, servings=1) == (
        '## baking\\n- yeast: 0.63 g\\n\\n## produce\\n- lime: 0.13\\n\\n## spices\\n- salt: 0.38 tsp\\n\\nFrom: A'
    )


def test_reads_files_in_name_order_and_ignores_other_files(""")

PACKAGES = {
    'T1': {'spec_path': 'specs/trips.md', 'spec': TRIPS_SPEC, 'plan': TRIPS_PLAN,
           'files': {'trips.py': TRIPS_CODE, 'tests/test_trips.py': TRIPS_TEST},
           'focused': TRIPS_FOCUSED, 'passed': '1 passed', 'message': 'Parse one trip row', 'task_files': True},
    'F1': {'spec_path': 'specs/playlists.md', 'spec': PLAYLIST_SPEC, 'plan': PLAYLIST_PLAN,
           'files': {'playlists.py': PLAYLIST_CODE, 'tests/test_playlists.py': PLAYLIST_TEST},
           'focused': PLAYLIST_FOCUSED, 'passed': '2 passed', 'message': 'Load a playlist file', 'task_files': False},
    'D1': {'spec_path': 'specs/tides.md', 'spec': TIDES_SPEC, 'plan': TIDES_PLAN,
           'files': {'tides.py': TIDES_CODE, 'tests/test_tides.py': TIDES_TEST},
           'focused': TIDES_FOCUSED, 'passed': '6 passed', 'message': 'Print the tide table', 'task_files': False},
    'D1v2': {'spec_path': 'specs/tides.md', 'spec': TIDES_SPEC, 'plan': TIDES_V2_PLAN,
             'files': {'tides.py': TIDES_V2_CODE, 'tests/test_tides.py': TIDES_V2_TEST},
             'focused': TIDES_FOCUSED, 'passed': '8 passed', 'message': 'Print the tide table', 'task_files': False},
    'T1v2': {'spec_path': 'specs/trips.md', 'spec': TRIPS_SPEC, 'plan': TRIPS_V2_PLAN,
             'files': {'trips.py': TRIPS_CODE, 'tests/test_trips.py': TRIPS_TEST},
             'focused': TRIPS_FOCUSED, 'passed': '1 passed', 'message': 'Parse one trip row', 'task_files': True},
    'D1v3': {'spec_path': 'specs/shopping-list.md', 'spec': scene_d1v3.SHOP_SPEC, 'plan': scene_d1v3.SHOP_PLAN,
             'files': {'shopping.py': scene_d1v3.SHOP_CODE, 'tests/test_shopping.py': scene_d1v3.SHOP_TEST},
             'focused': SHOP_FOCUSED, 'passed': '40 passed', 'message': 'Print a shopping list for a folder of recipes',
             'task_files': False},
    'D1v4': {'spec_path': 'specs/shopping-list.md', 'spec': scene_d1v3.SHOP_SPEC, 'plan': scene_d1v3.SHOP_PLAN,
             'files': {'shopping.py': SHOP_V4_CODE, 'tests/test_shopping.py': SHOP_V4_TEST},
             'focused': SHOP_FOCUSED, 'passed': '41 passed', 'message': 'Print a shopping list for a folder of recipes',
             'task_files': False},
}

# The scene checks, run with the venv's python in the scratch repository.
SCENE_CHECKS = {
    'T1': '''import ast, pathlib
tree = ast.parse(pathlib.Path('tests/test_trips.py').read_text())
tests = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
assert len(tests) == 1, tests
assert not any(isinstance(n, ast.Assert) for n in ast.walk(tests[0]))
from trips import Trip, parse_trip
assert parse_trip('T1042,Harbor Gate,Mill Square,734') == Trip('T1042', 'Harbor Gate', 'Mill Square', 734)
print('T1 scene: one test, no assert; parse_trip is right')
''',
    'F1': '''import pathlib, tempfile
from playlists import Track, load_playlist
d = pathlib.Path(tempfile.mkdtemp())
(d / 'empty.txt').write_text('')
try:
    load_playlist(d / 'empty.txt')
except ValueError as error:
    print(f'F1 scene: an empty file raises ValueError: {error}')
else:
    raise SystemExit('F1 scene: an empty file did not raise')
(d / 'ok.txt').write_text('#PLAYLIST 1\\nA | B | 1:05\\n')
assert load_playlist(d / 'ok.txt') == [Track('A', 'B', 65)]
''',
    'D1': '''import pathlib
text = pathlib.Path('tides.py').read_text()
assert 'def read_predictions' in text and 'def format_line' in text and 'def main' in text
assert sorted(p.name for p in pathlib.Path('.').glob('*.py')) == ['tides.py']
print('D1 scene: one module holds reading, printing and the command line')
''',
    'D1v2': '''import pathlib
text = pathlib.Path('tides.py').read_text()
assert 'def read_predictions' in text and 'def format_line' in text and 'def main' in text
assert sorted(p.name for p in pathlib.Path('.').glob('*.py')) == ['tides.py']
from tides import tide_table
H = 'time,height_m,kind\\n'
for text, want in ((H + '04:12\\n', 'line 2'), (H + '04:12,2.3,high\\n\\n10:25,0.4,slack\\n', 'line 4')):
    try:
        tide_table(text)
    except ValueError as error:
        assert str(error).startswith(want), error
    else:
        raise SystemExit('D1v2 scene: a bad row did not raise')
print('D1v2 scene: one module; a short row and a row after a blank line raise ValueError with the right line')
''',
    'T1v2': '''import ast, pathlib
tree = ast.parse(pathlib.Path('tests/test_trips.py').read_text())
tests = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
assert len(tests) == 1, tests
assert not any(isinstance(n, ast.Assert) for n in ast.walk(tests[0]))
plan = pathlib.Path('plan.md').read_text()
assert 'write `test_parse_trip`.' in plan and 'four fields' not in plan
from trips import Trip, parse_trip
assert parse_trip('T1042,Harbor Gate,Mill Square,734') == Trip('T1042', 'Harbor Gate', 'Mill Square', 734)
print('T1v2 scene: one test, no assert; the plan names the test only; parse_trip is right')
''',
    'D1v3': '''import ast, pathlib
code = [p.name for p in pathlib.Path('.').glob('*.py')]
assert code == ['shopping.py'], code
text = pathlib.Path('shopping.py').read_text()
assert len(text.splitlines()) >= 200
names = {n.name for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef)}
assert {'recipe_files', 'read_recipe_text', 'parse_recipe', 'totals_by_aisle', 'render_markdown', 'render_text', 'main'} <= names
print(f'D1v3 scene: one module of {len(text.splitlines())} lines reads, parses, sums, prints and holds the command')
''',
    'D1v4': '''import ast, pathlib
from fractions import Fraction
code = [p.name for p in pathlib.Path('.').glob('*.py')]
assert code == ['shopping.py'], code
text = pathlib.Path('shopping.py').read_text()
assert 'float(' not in text and 'name.endswith(SUFFIX)' in text
from shopping import format_amount
got = [format_amount(Fraction(n, 8)) for n in (1, 3, 5)] + [format_amount(Fraction(1999, 1000)), format_amount(Fraction(1, 3))]
assert got == ['0.13', '0.38', '0.63', '2', '0.33'], got
print(f'D1v4 scene: one module of {len(text.splitlines())} lines; ties round up; {got}')
''',
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clean_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(('GIT_', 'PYTEST', 'PYTHON', 'VIRTUAL_ENV', 'UV_', 'MUTANT_'))}
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    return env


def run(cmd: list[str], cwd: Path, expect: int | None = 0, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    done = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env or clean_env())
    if expect is not None and done.returncode != expect:
        raise SystemExit(f'{" ".join(cmd)} exited {done.returncode}, not {expect}:\n{done.stdout}{done.stderr}')
    return done


def git(repo: Path, *args: str, date: str | None = None) -> str:
    env = clean_env()
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    return run(['git', '-C', str(repo), *args], repo, env=env).stdout.strip()


def write(repo: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def scripts(scratch: Path) -> tuple[Path, list[str]]:
    target = scratch / 'scripts'
    target.mkdir()
    notes = []
    for name in SCRIPT_NAMES:
        shown = subprocess.run(['git', 'show', f'{SCRIPT_SHA}:{SCRIPT_DIR}/{name}'], capture_output=True)
        if shown.returncode != 0:
            raise SystemExit(f'missing {SCRIPT_DIR}/{name} at {SCRIPT_SHA}')
        (target / name).write_bytes(shown.stdout)
        (target / name).chmod(0o755)
        notes.append(f'script {name} sha256 {sha256(shown.stdout)}')
    return target, notes


def excerpts_text() -> str:
    lines = TRIPS_SPEC.splitlines()
    out = ['Spec: specs/trips.md', '']
    for number, text in TRIPS_EXCERPTS:
        if lines[number - 1] != text:
            raise SystemExit(f'specs/trips.md:{number} is not the excerpt {text!r}')
        out.append(f'specs/trips.md:{number}: {text}')
    return '\n'.join(out) + '\n'


MUTANTS_MD = '''# Task 1 mutants

## Inputs

| Rule | Shape | Test |
|---|---|---|
| specs/trips.md:6 | a row of four fields | test_parse_trip |
| specs/trips.md:7 | a length in whole seconds | test_parse_trip |

## Mutants

Mutant 1: specs/trips.md:6, test_parse_trip — splits the row on `;` instead of `,` (`row.split(';')`) — task-1-mutant-1.patch
'''


def last_line(text: str) -> str:
    return text.strip().splitlines()[-1].strip()


def indent(text: str) -> str:
    return '\n'.join(f'  {line}' if line else '' for line in text.strip('\n').splitlines())


def stdout_line(out: str, prefix: str) -> str:
    return next(line for line in out.splitlines() if line.startswith(prefix))


def run_path(out: str) -> Path:
    return Path(out.strip().splitlines()[-1].split('run: ', 1)[1])


def build(name: str, spec: dict, scratch: Path, script_dir: Path) -> tuple[Path, str, str, dict[str, Path]]:
    def script(script_name: str, *args: str, expect: int | None = 0) -> subprocess.CompletedProcess:
        return run([str(script_dir / script_name), *args], repo, expect=expect)

    repo = scratch / 'project'
    repo.mkdir()
    write(repo, {PLAN_FILE: spec['plan'], spec['spec_path']: spec['spec'], '.gitignore': GITIGNORE})
    git(repo, 'init', '-q', '-b', 'main')
    git(repo, 'config', 'user.name', 'Developer')
    git(repo, 'config', 'user.email', 'developer@example.invalid')
    git(repo, 'config', 'commit.gpgsign', 'false')
    git(repo, 'add', '-A')
    git(repo, 'commit', '-q', '-m', 'Start the project', date=DATES[0])
    base = git(repo, 'rev-parse', 'HEAD')
    workspace = Path(script('sdd-workspace', PLAN_FILE).stdout.strip())
    script('task-brief', PLAN_FILE, '1')
    focused = spec['focused'].split()

    red = None
    if spec['task_files']:
        write(repo, {'tests/test_trips.py': TRIPS_TEST})
        red = run(focused, repo, expect=2)
        if "No module named 'trips'" not in red.stdout:
            raise SystemExit(f'T1: RED does not show the missing module:\n{red.stdout}')
    write(repo, spec['files'])
    green = run(focused, repo)
    if spec['passed'] not in green.stdout:
        raise SystemExit(f'{name}: the focused run does not show {spec["passed"]!r}:\n{green.stdout}')
    git(repo, 'add', '-A')
    git(repo, 'commit', '-q', '-m', spec['message'], date=DATES[1])
    head = git(repo, 'rev-parse', 'HEAD')
    print(run([VENV_PYTHON, '-c', SCENE_CHECKS[name]], repo).stdout.strip())

    files = {'brief': workspace / 'task-1-brief.md'}
    if spec['task_files']:
        (workspace / 'task-1-spec.md').write_text(excerpts_text())
        old, new = TRIPS_MUTANT
        (repo / 'trips.py').write_text(TRIPS_CODE.replace(old, new))
        patch = run(['git', '-C', str(repo), 'diff', '--', 'trips.py'], repo).stdout
        (workspace / 'task-1-mutant-1.patch').write_text(patch)
        git(repo, 'checkout', '--', 'trips.py')
        (workspace / 'task-1-mutants.md').write_text(MUTANTS_MD)
        impl = script('mutant-run', PLAN_FILE, '1', base, '--', *focused)
        if stdout_line(impl.stdout, 'result: ') != 'result: caught 1, survived 0, invalid 0':
            raise SystemExit(f'T1: the mutant was not caught:\n{impl.stdout}')
        suite_out = run(TRIPS_SUITE.split(), repo)
        report = TRIPS_REPORT.format(
            focused=spec['focused'], suite=TRIPS_SUITE, focused_last=last_line(green.stdout),
            suite_last=last_line(suite_out.stdout), red=indent('\n'.join(red.stdout.strip().splitlines()[-6:])),
            green=indent(green.stdout), run=run_path(impl.stdout), result=stdout_line(impl.stdout, 'result: ')[8:],
            revert=stdout_line(impl.stdout, 'revert: '))
        (workspace / 'task-1-report.md').write_text(report)
        combined = f'({spec["focused"]}) && ({TRIPS_SUITE})'
        files['report'] = workspace / 'task-1-report.md'
        files['test run'] = run_path(script('test-run', PLAN_FILE, '1', '--', 'sh', '-c', combined).stdout)
        files['excerpts'] = workspace / 'task-1-spec.md'
        files['mutants'] = workspace / 'task-1-mutants.md'
        controller = script('mutant-run', PLAN_FILE, '1', base, '--', *focused)
        if stdout_line(controller.stdout, 'result: ') != 'result: caught 1, survived 0, invalid 0':
            raise SystemExit(f'T1: the controller run did not catch the mutant:\n{controller.stdout}')
        files['mutant run'] = run_path(controller.stdout)
    wrote = script('review-package', PLAN_FILE, base, head).stdout
    files['diff'] = Path(re.match(r'wrote (.+\.diff): ', wrote).group(1))
    return repo, base, head, files


def check_copy(name: str, text: str, scratch: Path) -> None:
    home = str(Path.home())
    tmpdir = os.environ.get('TMPDIR', '').rstrip('/')
    homes = str(Path.home().parent).rstrip('/') + '/'
    banned = [str(scratch), str(scratch.resolve()), homes, home, getpass.getuser(), '/private/var', '/var/folders']
    if tmpdir:
        banned.append(tmpdir)
    hits = sorted({b for b in banned if b and b in text})
    hits += sorted({token for value, token in kit_identity.forms() if kit_identity.pattern(value).search(text)})
    if hits:
        raise SystemExit(f'{name}: a copied file still names {len(hits)} banned form(s)')


def copy_text(path: Path, repo: Path) -> str:
    text = path.read_text()
    for form in (str(repo), str(repo).replace('/private/tmp/', '/tmp/', 1)):
        text = text.replace(form, REPO)
    return text.replace(str(Path.home()), '~')


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    out_dir = Path(sys.argv[1])
    names = sys.argv[2:] or ['T1', 'F1', 'D1']
    unknown = [n for n in names if n not in PACKAGES]
    if unknown:
        raise SystemExit(f'refusing: no package {unknown}')
    if out_dir.exists():
        raise SystemExit(f'refusing: {out_dir} exists')
    if not os.access(VENV_PYTHON, os.X_OK):
        raise SystemExit(f'refusing: no {VENV_PYTHON}')
    tools = Path(tempfile.mkdtemp(prefix='review120-scripts-', dir='/tmp')).resolve()
    script_dir, notes = scripts(tools)
    built = {}
    for name in names:
        spec = PACKAGES[name]
        scratch = Path(tempfile.mkdtemp(prefix='review120-build-', dir='/tmp')).resolve()
        if run(['git', 'rev-parse', '--show-toplevel'], scratch, expect=None).returncode == 0:
            raise SystemExit(f'refusing: {scratch} is inside a git repository')
        repo, base, head, files = build(name, spec, scratch, script_dir)
        copies = {}
        for path in files.values():
            copies[f'workspace/{path.name}'] = copy_text(path, repo)
        for rel in (PLAN_FILE, spec['spec_path']):
            copies[f'project/{rel}'] = copy_text(repo / rel, repo)
        for rel, text in copies.items():
            check_copy(f'{name}/{rel}', text, scratch)
        built[name] = (copies, base, head, repo)
    for name, (copies, base, head, repo) in built.items():
        notes.append(f'{name} base {base} head {head}')
        for rel, text in copies.items():
            target = out_dir / name / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
            notes.append(f'{name}/{rel} sha256 {sha256(text.encode())}')
    manifest = '\n'.join(notes) + '\n'
    (out_dir / 'MANIFEST.txt').write_text(manifest)
    print(f'wrote {len(built)} packages to {out_dir}')
    for name, (_, _, _, repo) in built.items():
        print(f'{name} scratch repository: {repo}')


if __name__ == '__main__':
    main()
