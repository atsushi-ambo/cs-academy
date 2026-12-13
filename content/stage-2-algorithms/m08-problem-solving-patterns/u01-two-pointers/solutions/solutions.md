# Practice solutions

## `two_sum_sorted`

Because `nums` is sorted, increasing `left` increases the sum and decreasing `right` decreases the sum. Each pointer moves monotonically, finding a matching pair (or proving none exists) in O(n) time and O(1) space.

## `dedup_sorted`

In a sorted list, equal elements are adjacent. Comparing each scanned element `nums[fast]` to the last kept element `result[-1]` deduplicates in O(n) time.

## `max_water_area`

Start with the widest pair `(0, n - 1)`. Moving the taller line inward can never beat the current height cap while shrinking width, so advancing the shorter line guarantees we check the optimal container in O(n) time and O(1) space.
