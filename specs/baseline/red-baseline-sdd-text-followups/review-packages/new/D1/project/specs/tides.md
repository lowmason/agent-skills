# Tide table

The harbour office publishes each day's tide predictions as CSV text with the header `time,height_m,kind`. Each row gives a time as `HH:MM`, a height in metres and the kind, `high` or `low`.

`tide_table(csv_text: str) -> str` in `tides.py` returns the day's predictions as a printable table: one line for each row, in time order, as `HH:MM  high   2.31 m` (the kind left-aligned in a field of 6 characters, the height with two decimals, right-aligned in a field of 5).

A row whose kind is not `high` or `low`, or whose time or height cannot be read, raises `ValueError` that names the row's line number.

`python tides.py <file>` prints the table for the CSV file `<file>`.
