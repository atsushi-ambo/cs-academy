# Solutions

## `estimate_qps`

Validate that user counts and request counts are non-negative and that `peak_factor` is at least 1.
Divide daily requests by 86,400 seconds and round both average and peak QPS to two decimals.
Time and space complexity are O(1).

## `estimate_storage_gb`

Reject negative inputs, multiply daily writes by record size and total days (`365 * years`), and convert decimal bytes to gigabytes by dividing by `1_000_000_000`.
Time and space complexity are O(1).

## `find_bottlenecks`

Iterate over keys present in both `metrics` and `limits`, keep those where `metrics[name] > limits[name]`, and sort the result.
With `m` metrics and `k` bottlenecks, checking takes O(m) time and sorting takes O(k log k) time. Extra space is O(k).

## Next practice

- Add bandwidth estimation in Mbps alongside QPS and storage
- Compare single-region and multi-region server counts
- Practice stating requirements before writing numbers
