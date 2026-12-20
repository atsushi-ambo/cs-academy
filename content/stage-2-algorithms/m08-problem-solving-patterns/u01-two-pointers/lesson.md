# Two pointers

The **two-pointers** pattern replaces `O(n^2)` nested loops with one `O(n)` pass and `O(1)` extra space by moving two indices monotonically.

## Mental model

1. **Opposite-direction pointers** (`left = 0`, `right = len(nums) - 1`): start at both ends of a sorted array or symmetric string and step inward until `left >= right`, pruning impossible pairs at every step.
2. **Same-direction (slow / fast) pointers**: `fast` inspects every element while `slow` marks the end of the kept prefix for **in-place** deduplication or partitioning.

```text
Opposite-direction (Sorted Two Sum, target = 11):
  [ 1,   3,   5,   8,  12 ]
   left               right   1 + 12 = 13 > 11 -> right -= 1

Same-direction (In-place dedup):
  [ 1,   1,   2,   3 ]
  slow  fast                  nums[fast] == nums[slow] -> advance fast
```

| Variant | Start | Loop condition | Classic problems |
|---|---|---|---|
| Opposite ends | `left=0, right=n-1` | `while left < right:` | Two Sum II, Palindrome, Container With Most Water |
| Slow / fast | `slow=0, fast=0` | `for fast in range(n):` | Remove Duplicates, Move Zeroes |
| Two-list merge | `i=0, j=0` | `while i < m and j < n:` | Merge Sorted Array, Is Subsequence |

## Worked trace: Container With Most Water

For `heights = [1, 8, 6, 2, 5, 4, 8, 3, 7]`:
1. `left=0 (1), right=8 (7)`: area `min(1, 7) * 8 = 8`. Since `1 < 7`, keeping `left` and moving `right` only shrinks width with height `<= 1`, so `left += 1`.
2. `left=1 (8), right=8 (7)`: area `min(8, 7) * 7 = 49` (best). `7 < 8` → `right -= 1`.
3. Continue until `left == right`; max area stays `49` in `O(n)` time.

## Common mistakes & edge cases

- **Unsorted input**: opposite-end Two Sum assumes sorted order; use a hash map or sort first if unsorted.
- **`left < right` vs `left <= right`**: distinct-pair problems need `left < right` so one element never pairs with itself.
- **Clobbering unread items**: in slow/fast compaction, keep `slow <= fast`.

## Interview pattern takeaway

When an array is **sorted** or asks for a palindrome, pair sum, 3Sum, or `O(1)`-space in-place compaction, reach for Two Pointers.

## ポイント要約（日本語）

- **Two Pointers**は2つの添字を一方向に進め、`O(n^2)` の全探索を `O(n)` 時間・`O(1)` 空間へ削減します。
- **対向ポインタ**はソート済み配列の2要素和・回文判定・Container With Most Water に、**同方向ポインタ（slow / fast）**は重複除去や0移動のインプレース処理に使います。
- 未ソート配列では使えない点や、ペア探索の `left < right` 条件に注意してください。
