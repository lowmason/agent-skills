# Trip Rows Implementation Plan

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
