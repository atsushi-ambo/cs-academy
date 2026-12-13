# Solutions

## `downsample_avg`

Bucket each `(ts, value)` by `(ts // bucket_sec) * bucket_sec`, average the values in each bucket rounded to 2 decimals, and return buckets sorted by timestamp. Runs in O(N + B log B).

## `evaluate_threshold_alert`

Sort points by timestamp, scan once maintaining a consecutive-breach `streak`, reset on any point `<= threshold`, and return `True` once `streak >= min_consecutive`. Runs in O(N log N).

## `group_alerts`

Extract a tuple of label values for `group_by_keys` (defaulting missing labels to `""`) and append each alert's name to that group's list. Runs in O(A * K) for `A` alerts and `K` keys.

## Next practice

- Extend `downsample_avg` to emit `(min, avg, max)` summaries per bucket
- Add an inhibition rule that suppresses `HighLatency` when `HostDown` is firing for the same host
