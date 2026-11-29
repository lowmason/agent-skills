# Shopping list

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
