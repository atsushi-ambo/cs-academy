# Solutions

## `rows_to_columns`

Initializing one list per requested column and appending `row.get(col)` transposes row-oriented dictionaries into aligned column lists while filling missing fields with `None`.
For `r` rows and `c` columns, time and space are both O(r * c).

## `rle_encode`

A single linear pass merges adjacent identical values by incrementing the count on the last `(value, count)` tuple in `runs`.
For `n` values, time is O(n) and space is O(k) where `k` is the number of runs.

## `columnar_filter_sum`

Zipping only `columns[filter_col]` and `columns[sum_col]` models column pruning: all other columns remain untouched.
For `n` rows, time is O(n) and extra space is O(1).

## Next practice

- Implement bitmap encoding for low-cardinality columns
- Compute a sum directly over RLE-encoded runs without decoding first
- Sort multiple aligned columns together by a composite sort key
