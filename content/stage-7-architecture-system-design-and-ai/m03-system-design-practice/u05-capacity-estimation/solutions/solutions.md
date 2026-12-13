# Solutions

## `estimate_qps`

Validate non-negative traffic inputs and `peak_multiplier >= 1`. Divide daily actions by `86400` seconds to obtain average QPS, then multiply by `peak_multiplier` for peak QPS. Runs in O(1) time.

## `estimate_storage_gb`

Multiply daily bytes by `365 * years * replication_factor`, then divide by `1_000_000_000` (decimal GB). Runs in O(1) time.

## `estimate_cache_gb`

Compute total daily read bytes, take the `hot_ratio` fraction (default 20% from the 80/20 rule), and convert to decimal GB. Runs in O(1) time.

## Next practice

- Add a bandwidth estimator returning both MB/s and Mbps
- Factor in compression ratios for JSON or image payloads
