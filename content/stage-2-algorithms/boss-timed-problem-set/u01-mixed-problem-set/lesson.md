# Stage 2 Boss: Mixed problem set

This capstone brings together all five core Stage 2 problem-solving patterns in
a single timed session:

1. **Two pointers** (`two_sum_closest`) — O(n) scan on a sorted array.
2. **Sliding window** (`max_k_distinct_len`) — O(n) variable-size window with a frequency map.
3. **Prefix sums + hash map** (`longest_zero_sum_subarray`) — O(n) first-seen prefix index map.
4. **Monotonic stack** (`next_smaller_distances`) — O(n) increasing index stack.
5. **Intervals & greedy** (`min_arrows_to_burst`) — O(n log n) earliest-end greedy placement.

## How to explain a solution in English

A strong 2-minute engineering explanation follows four beats:

1. **Restate & brute force**: "A nested loop would check all pairs in `O(n^2)`."
2. **Pattern & invariant**: "Because the array is sorted / we track earliest prefix indices / we sort by end time, ..."
3. **Complexity**: "Each element is processed at most twice, giving `O(n)` time and `O(n)` space."
4. **Edge cases**: "Empty input, ties, negative values, or touching interval endpoints."
