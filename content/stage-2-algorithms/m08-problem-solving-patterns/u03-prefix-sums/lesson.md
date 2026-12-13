# Prefix sums

A **prefix sum** array stores the cumulative sum from index `0` up to each
position, turning repeated range-sum queries from `O(n)` into `O(1)`.

## 1. 1-padded prefix array

```python
prefix = [0]
for x in nums:
    prefix.append(prefix[-1] + x)
```

For any inclusive range `[left, right]`:

```python
range_sum = prefix[right + 1] - prefix[left]
```

## 2. Pivot index in O(1) space

If you only need the sums to the left and right of index `i`:

```python
right_sum = total - left_sum - nums[i]
```

## 3. Prefix sums + hash map

To count subarrays with sum `k` (even when `nums` has negative numbers):

```python
seen = {0: 1}
total = count = 0
for x in nums:
    total += x
    count += seen.get(total - k, 0)
    seen[total] = seen.get(total, 0) + 1
```

Every previous prefix equal to `total - k` defines a valid subarray ending at
the current index.
