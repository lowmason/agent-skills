# Tide Table Implementation Plan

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
  - `test_rejects_a_short_row`: a row with only a time raises `ValueError` that names line 2.
  - `test_names_the_line_after_a_blank_line`: after a blank line, a row of kind `slack` on line 4 raises `ValueError` that names line 4.
  - `test_main_prints_the_table`: `main([path])` prints the table for the file.

- [ ] **Step 2: Implement `tide_table` and `main`** in `tides.py`, as `specs/tides.md` says.

- [ ] **Step 3: Run the tests to see them pass**

Run: `/tmp/mt-venv/bin/python -m pytest -q tests/test_tides.py`
Expected: PASS (8 passed).

- [ ] **Step 4: Commit**

```bash
git add tides.py tests/test_tides.py
git commit -m "Print the tide table"
```
