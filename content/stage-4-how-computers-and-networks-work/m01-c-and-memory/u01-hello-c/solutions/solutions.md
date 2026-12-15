# Practice solutions

## `expand_defines`

Look up each token in `macros` with `macros.get(tok, tok)` and return a new list without mutating the inputs. Time is O(n) and space is O(n).

## `missing_symbols`

Convert `defined` to a set for O(1) lookups, collect unique needed symbols not present in `defined`, and return them sorted.
