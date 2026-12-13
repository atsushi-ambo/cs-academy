# Two pointers

The **two-pointers** pattern replaces `O(n^2)` nested loops with a single `O(n)`
pass and `O(1)` extra space by maintaining two indices that move monotonically.

## 1. Opposite-direction pointers

Start `left = 0` and `right = len(nums) - 1`, then step inward based on a
sorted or symmetric property:

- **Sorted Two Sum**: if `nums[left] + nums[right] < target`, move `left += 1`;
  if greater, move `right -= 1`.
- **Palindrome check**: compare `s[left]` and `s[right]` while `left < right`.
- **Container With Most Water**: compute `min(h[left], h[right]) * (right - left)`
  and advance the shorter side.

## 2. Same-direction (slow / fast) pointers

`fast` explores every element while `slow` tracks the end of the accepted
prefix. This powers in-place deduplication, partitioning, and removing zeros in
a single linear scan.
