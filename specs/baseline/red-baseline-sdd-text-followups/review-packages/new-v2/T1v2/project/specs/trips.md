# Trip rows

The docks write a nightly export of the day's bike trips, one trip on each line.

`parse_trip(row: str) -> Trip` in `trips.py` reads one line of the export.
A row has four fields, separated by commas: the trip id, the start station, the end station and the trip's length in whole seconds.
`Trip` is a frozen dataclass with the fields `trip_id`, `start_station` and `end_station` (each a `str`) and `seconds` (an `int`).
