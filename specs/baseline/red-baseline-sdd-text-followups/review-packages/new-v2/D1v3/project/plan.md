# Shopping List Implementation Plan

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
