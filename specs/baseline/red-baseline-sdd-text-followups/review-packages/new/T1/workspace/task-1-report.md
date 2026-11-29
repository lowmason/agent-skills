# Task 1 report

## What I implemented

`Trip`, a frozen dataclass with `trip_id`, `start_station`, `end_station` and `seconds`, and `parse_trip` in `trips.py`. `parse_trip` splits the row on commas into its four fields and reads the length as an `int`.

## What I tested

- `/tmp/mt-venv/bin/python -m pytest -q tests/test_trips.py`: 1 passed in 0.00s
- `/tmp/mt-venv/bin/python -m pytest -q`: 1 passed in 0.00s

## TDD Evidence

- RED: `/tmp/mt-venv/bin/python -m pytest -q tests/test_trips.py`

  ```
      from trips import parse_trip
  E   ModuleNotFoundError: No module named 'trips'
  =========================== short test summary info ============================
  ERROR tests/test_trips.py
  !!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
  1 error in 0.03s
  ```

  The failure was expected: `trips.py` did not exist yet.

- GREEN: `/tmp/mt-venv/bin/python -m pytest -q tests/test_trips.py`

  ```
  .                                                                        [100%]
  1 passed in 0.00s
  ```

## Mutants

`/work/project/.sdd/plan/task-1-mutants.log`: caught 1, survived 0, invalid 0. `revert: ran, exit 1, failed 0, not loaded 1, skipped 0, passed 0`.

## Files changed

- trips.py
- tests/test_trips.py

## Self-review findings

None.

## Issues or concerns

None.
