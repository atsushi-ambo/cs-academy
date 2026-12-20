# Prefix sums

A **prefix sum** array stores cumulative sums from index `0` up to each position, turning repeated range-sum queries from `O(n)` into `O(1)`.

## Mental model

Build a **1-padded prefix array** (`prefix[0] = 0`, `prefix.append(prefix[-1] + x)`). Any inclusive range `[left, right]` is `prefix[right + 1] - prefix[left]`. Pairing a running sum with a **hash map** handles subarray-sum counts even with **negative numbers**.

```text
nums:   [ 3,  -2,   5,  -1,   4 ]
prefix: [ 0,   3,   1,   6,   5,   9 ]
sum(nums[1..3]) = prefix[4] - prefix[1] = 5 - 3 = 2
```

| Pattern | Extra space | Time | Negatives? | Example |
|---|---|---|---|---|
| 1-padded `prefix` | `O(n)` | `O(n)` build, `O(1)` query | Yes | Range Sum Query |
| `right_sum = total - left_sum - nums[i]` | `O(1)` | `O(n)` | Yes | Find Pivot Index |
| Running sum + `seen` dict | `O(n)` | `O(n)` | Yes | Subarray Sum Equals K |

## Worked trace: Count subarrays summing to `k = 3` (`[1, 2, -1, 1, 2]`)

Start with `seen = {0: 1}`, `total = 0`, `count = 0`:
1. `x = 1`: `total = 1`, `seen.get(1 - 3) = 0` → `seen = {0: 1, 1: 1}`.
2. `x = 2`: `total = 3`, `seen.get(0) = 1` → `count = 1`, `seen[3] = 1`.
3. `x = -1`: `total = 2`, `seen.get(-1) = 0` → `seen[2] = 1`.
4. `x = 1`: `total = 3`, `seen.get(0) = 1` → `count = 2`, `seen[3] = 2`.
5. `x = 2`: `total = 5`, `seen.get(2) = 1` → `count = 3`, `seen[5] = 1`.

## Common mistakes & edge cases

- **No padding zero**: skipping `prefix[0] = 0` causes off-by-one bugs when `left == 0`.
- **Missing `{0: 1}`**: without `0: 1`, subarrays starting at index `0` with sum `k` are missed.
- **Updating `seen` before querying**: for `k == 0`, always add `seen.get(total - k, 0)` *before* incrementing `seen[total]`.

## Interview pattern takeaway

Use **Prefix Sum + Hash Map** for subarray sum counts or divisibility whenever **negative numbers** break sliding window monotonicity.

## ポイント要約（日本語）

- **累積和**は先頭 `0` パディングの配列を前計算し、区間 `[left, right]` の和を `prefix[right + 1] - prefix[left]` の `O(1)` で求めます。
- **ピボット位置**は `right_sum = total - left_sum - nums[i]` で `O(1)` 空間のまま判定できます。
- 負数を含む部分配列和のカウントは `seen = {0: 1}` から始めて、*先に `total - k` を検索してから `seen[total]` を更新*します。
