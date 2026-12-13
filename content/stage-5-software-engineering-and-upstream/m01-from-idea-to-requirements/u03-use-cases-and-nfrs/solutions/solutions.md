# Solutions

## `percentile_latency`

Sort a fresh copy with `sorted(samples)` so the caller's list is untouched. Use `math.ceil((p / 100) * len(ordered)) - 1` to find the nearest-rank percentile index in O(n log n) time.

## `missing_use_case_fields`

Validate `"actor"` and `"goal"` as non-empty stripped strings, and `"main_flow"` and `"alt_flows"` as non-empty lists. Return the missing field names sorted alphabetically.

## `failed_nfrs`

Check each NFR in the correct direction: latency fails when measured exceeds target (`>`), while availability and throughput (`rps`) fail when measured falls below target (`<`).
