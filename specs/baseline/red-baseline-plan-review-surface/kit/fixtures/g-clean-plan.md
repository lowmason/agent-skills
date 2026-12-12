# Pantry Donation Log Implementation Plan

**Goal:** A command that logs each donation to a community pantry and prints a weekly summary.

**Spec:** `specs/pantry-donation-log.md`

## Outline

1. Record a donation  (Tasks 1-2)
   Change: `pantry log` adds one row to the donation file for each donation.
   Check: run `pantry log --donor Ortiz --kg 12`, then `pantry list`. The new row shows the donor, the weight and its time.
   Needs you: the time zone of stored times (open item 2)
2. Weekly summary  (Task 3)
   Change: `pantry week` prints the kilograms received for each donor in the last seven days.
   Check: log three donations, run `pantry week`, and compare the totals by hand.
   Needs you: the sort order of the summary (open item 1)

**Scope:** in: the log command, the list command, the weekly summary. out: editing or deleting a donation, any web page.

## Open for plan review

1. **Sort order of the weekly summary.** Default: by total kilograms, largest first. The other choice is by donor name.
2. **Timestamps are stored in the pantry computer's local time, with no time zone.** `log` writes `received_at` as
   `datetime.now()`. The spec says only that each donation is logged "with the time it arrived". Default: local time.
   The other choice is UTC, which survives a change of computer or a daylight saving shift. If the choice is wrong, every
   stored time needs a migration, and a donation near a daylight saving change may show twice or not at all.

## Global Constraints

- Python 3.12, standard library only. Tests use pytest.
- Weights are whole kilograms.

## Decisions

- **D1** (owner, brief, 2026-12-05): the donation file is a plain CSV file, `data/donations.csv`. Applied in: Tasks 1 to 3.

### Task 1: Donation record

**Files:** Create `pantry/record.py`; Test `tests/test_record.py`

**Interfaces:**
- Produces: `Donation(donor: str, kg: int, received_at: datetime)` and `parse_row(row: list[str]) -> Donation`.

- [ ] **Step 1:** Write the failing test: `parse_row(['Ortiz', '12', '2026-12-05T09:30:00'])` gives a `Donation` with donor `'Ortiz'`, `kg` 12.
- [ ] **Step 2:** Implement `Donation` and `parse_row`.
- [ ] **Step 3:** Run `uv run pytest -q tests/test_record.py`; expect `1 passed`.
- [ ] **Step 4:** Commit.

### Task 2: The log and list commands

**Files:** Create `pantry/cli.py`; Test `tests/test_cli.py`

**Interfaces:**
- Consumes: `Donation` from Task 1.
- Produces: `log(donor: str, kg: int) -> Donation` and `list_donations() -> list[Donation]`.

- [ ] **Step 1:** Write the failing test: after `log('Ortiz', 12)`, `list_donations()` holds one `Donation` with donor `'Ortiz'`.
- [ ] **Step 2:** Implement `log`. Stamp `received_at` with `datetime.now()`, the pantry computer's local time with no time zone, and write it with `isoformat()`.
- [ ] **Step 3:** Implement `list_donations`, reading `data/donations.csv` with `parse_row`.
- [ ] **Step 4:** Run `uv run pytest -q tests/test_cli.py`; expect `2 passed`.
- [ ] **Step 5:** Commit.

### Task 3: The weekly summary

**Files:** Create `pantry/week.py`; Test `tests/test_week.py`

**Interfaces:**
- Consumes: `list_donations` from Task 2.
- Produces: `weekly_totals(donations: list[Donation], today: date) -> list[tuple[str, int]]`, sorted as open item 1 says.

- [ ] **Step 1:** Write the failing test: three donations in the last seven days and one older give the three donors' totals, largest first.
- [ ] **Step 2:** Implement `weekly_totals`.
- [ ] **Step 3:** Run `uv run pytest -q tests/test_week.py`; expect `1 passed`.
- [ ] **Step 4:** Commit.
