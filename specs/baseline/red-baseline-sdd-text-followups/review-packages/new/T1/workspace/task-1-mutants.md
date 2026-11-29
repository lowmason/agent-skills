# Task 1 mutants

## Inputs

| Rule | Shape | Test |
|---|---|---|
| specs/trips.md:6 | a row of four fields | test_parse_trip |
| specs/trips.md:7 | a length in whole seconds | test_parse_trip |

## Mutants

Mutant 1: specs/trips.md:6, test_parse_trip — splits the row on `;` instead of `,` (`row.split(';')`) — task-1-mutant-1.patch
