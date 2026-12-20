# Sliding window

A **sliding window** maintains a contiguous slice `[left..right]` and updates its state incrementally as `right` expands and `left` shrinks.

## Mental model

1. **Fixed-size window (`k`)**: compute the first window once, then update in `O(1)` via `window += nums[i] - nums[i - k]`.
2. **Variable-size window**: expand `right` and update state (sum, frequency `dict`, or `set`); while the constraint is broken (longest) or met (shortest), advance `left`. Because `left` and `right` only move rightward, each element enters and leaves at most once—**amortized `O(n)`** total time.

```text
Variable window (longest unique substring, s = "abca"):
  [a] -> [a b] -> [a b c] (len 3) -> [a b c a] (dup 'a') -> shrink -> [b c a]
```

| Goal | Shrink rule | Update `best` when? | Example |
|---|---|---|---|
| Fixed length `k` | Drop `nums[i - k]` | Every `i >= k - 1` | Max average subarray |
| Longest valid | `while invalid: shrink left` | After `while` loop | Longest unique substring |
| Shortest valid | `while valid: update best; shrink left` | Inside `while` loop | Min size subarray sum |

## Worked trace: Shortest subarray with `sum >= 7` (`[2, 3, 1, 2, 4, 3]`)

1. `right=0..2`: `[2, 3, 1]`, `total = 6 < 7`.
2. `right=3`: add `2` → `total = 8 >= 7`, `best = 4`. Shrink `left=0` (`-2` → `6`, `left=1`).
3. `right=4`: add `4` → `total = 10`, `best = 4`. Shrink `left=1` (`-3` → `7 >= 7`, `best = 3`, `left=2`), then `-1` (`6`, `left=3`).
4. `right=5`: add `3` → `total = 9`. Shrink `left=3` (`-2` → `7 >= 7`, `best = 2`, `left=4`), then `-4` (`3`). Answer: `2`.

## Common mistakes & edge cases

- **Negative numbers**: variable-size sum windows require **non-negative numbers** so shrinking lowers the sum; with negatives, use **prefix sums + hash map**.
- **Where to update `best`**: inside `while` for *shortest*, after `while` for *longest*.
- **Boundary inputs**: handle empty arrays or `k > len(nums)`.

## Interview pattern takeaway

Any problem asking for the **longest or shortest contiguous subarray/substring** with a monotonic constraint fits Sliding Window.

## ポイント要約（日本語）

- **スライディングウィンドウ**は連続部分配列 `[left..right]` を差分更新し、`O(n)` で最適区間を求めます。
- `left` と `right` は後戻りしないため、内側に `while` があっても合計は**償却 `O(n)`** になります。
- **最長**は違反解消の*後*、**最短**は条件成立の*最中*に答えを更新します。和の可変長窓は非負数が前提（負数ありなら累積和＋ハッシュ表）です。
