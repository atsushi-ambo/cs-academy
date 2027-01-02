# Solutions for Query Execution Engines and WAL Crash Recovery

## `hash_join`

Group `left_rows` into a dictionary of lists keyed by `row[left_key]` using `setdefault(...).append(row)` so duplicate keys preserve bucket order. Then iterate `right_rows` in probe order, look up `buckets.get(rrow[right_key], [])`, and append `{**lrow, **rrow}` so keys from `right_rows` overwrite overlapping keys from `left_rows`.

## `sort_merge_join`

Stably sort both input sequences by key (`pair[0]`). Walk with two pointers `i` and `j`, advancing whichever points to the smaller key. When `lk == rk`, scan the entire contiguous run of equal keys on both sides (`i_end` and `j_end`) and append every `(lk, lv, rv)` combination. Finally return `sorted(out)` so results are ordered by `(key, left_val, right_val)`.

## `wal_recover`

First collect the set of `committed` transaction IDs (those with a `"COMMIT"` record). In the Redo pass, iterate forward over `records` and apply each `"UPDATE"` record's `"after"` value (popping the key when `"after"` is `None`). In the Undo pass, iterate in reverse over `records` and revert every `"UPDATE"` whose `"tx"` is not in `committed` (handling both aborted and in-flight transactions) back to `"before"`, popping the key whenever `"before"` is `None`.
