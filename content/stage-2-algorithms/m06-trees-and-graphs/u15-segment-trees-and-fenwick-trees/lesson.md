# Range Queries at Scale: Fenwick Trees and Segment Trees

Suppose a live analytics dashboard tracks sales per second across 100,000 timestamps. Users constantly ask two things: *"Update timestamp `i`"* (**point update**) and *"Summarize `[left, right]`"* (**range query**).

- Plain array: O(1) update, O(n) query.
- **Prefix sum** array: O(n) update, O(1) query.
- **Fenwick tree** / **Segment tree**: **O(log n)** update *and* **O(log n)** query!

In Princeton **COS 226** and MIT **6.046**, these two structures bridge basic binary trees and high-throughput production systems.

## 1. The Fenwick Tree (Binary Indexed Tree)

Peter Fenwick noticed that any integer `k` can be decomposed into powers of two—just look at its **lowest set bit** (`k & -k`):

```text
  k = 7  (0111₂)  =  4 + 2 + 1
  Block [7..7]    (size 7 & -7 = 1)
  Block [5..6]    (size 6 & -6 = 2)
  Block [1..4]    (size 4 & -4 = 4)
```

In a **1-based** array `bit[1..n]`, entry `bit[i]` stores the sum of the block of length `i & -i` ending at `i`. Why 1-based? Because index `0` has `0 & -0 == 0`, which would trap any loop forever!

```text
Index:   1   2     3   4       5   6     7   8
Length:  1   2     1   4       1   2     1   8
Span:  [1] [1..2] [3] [1..4] [5] [5..6] [7] [1..8]
```

Two crisp loops move in opposite directions:

```python
# Point add: climb UP to every block that contains i
while i <= n:
    bit[i] += delta
    i += i & -i

# Prefix sum: step DOWN stripping lowest set bits
total = 0
while k > 0:
    total += bit[k]
    k -= k & -k
```

And because addition is an **invertible operation** (we have subtraction!), any inclusive range sum `[left, right]` is just:

```python
prefix(right + 1) - prefix(left)
```

Notice we can even build the initial Fenwick tree in **O(n)** time (instead of O(n log n)) by copying `values[i]` into `bit[i + 1]` and forwarding each `bit[i]` once to its immediate parent `i + (i & -i)`.

## 2. Iterative Segment Trees for Range Minimum Query (RMQ)

What about **range minimum query (RMQ)**? Knowing `min(arr[0..right])` and `min(arr[0..left-1])` does *not* tell you `min(arr[left..right])` because `min` is **not invertible**.

A **segment tree** stores explicit values for disjoint binary intervals. The **iterative segment tree** fits in a flat array of length `2n` with zero recursion overhead:

```text
values = [5, 2, 8, 1]   (n = 4)

              [1]                 tree[1]  = min(2, 1) = 1
            /     \
         [2]       [1]            tree[2]  = min(5, 2) = 2, tree[3] = min(8, 1) = 1
        /   \     /   \
      [5]   [2] [8]   [1]         tree[4..7] = values[0..3]
```

- **Build**: put `values` in `tree[n .. 2n-1]`, then walk backwards `i = n - 1` down to `1`: `tree[i] = min(tree[2*i], tree[2*i + 1])`.
- **Point set** `("set", idx, val)`: update leaf `pos = idx + n`, then climb `pos >>= 1` recomputing each parent from its two children.
- **Inclusive query** `("min", left, right)`: convert to the half-open interval **`[lo, hi) = [left + n, right + n + 1)`**:
  - If `lo` is odd (`lo & 1`), `tree[lo]` is a right child whose parent includes elements before `lo`. Fold `tree[lo]` into `ans` and increment `lo += 1`.
  - If `hi` is odd (`hi & 1`), decrement `hi -= 1` first, then fold `tree[hi]` into `ans`.
  - Shift both up one level: `lo >>= 1; hi >>= 1`.

Every level contributes at most 2 nodes, guaranteeing **O(log n)** worst-case query time!

## 3. Application: Inversion Count in O(n log n)

The **inversion count** of `nums` is the number of pairs `(i, j)` with `i < j` and `nums[i] > nums[j]`. For `[3, 1, 2]`, the inversions are `(3, 1)` and `(3, 2)` → count **2**.

Using a Fenwick tree plus **coordinate compression**:
1. Sort unique values and assign 1-based ranks `1..m`:
   `ranks = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}`.
2. Process each value `x` from left to right (with `seen` counting how many items came before it):
   - Query `le = prefix(ranks[x])`: how many earlier items are `<= x`.
   - The remaining `seen - le` earlier items are **strictly greater** than `x` → add to `inversions`.
   - Increment `bit` at `ranks[x]` by `1`, and bump `seen += 1`.

Even with negative numbers, duplicates, or billion-sized integers, coordinate compression shrinks the table to at most `n` entries and runs in **O(n log n)** time!

## Comparison Guide

| Structure | Query Time | Update Time | Space | Non-invertible ops (`min`/`max`)? |
| --- | --- | --- | --- | --- |
| Prefix sum array | O(1) | O(n) | O(n) | No |
| Fenwick tree (BIT) | O(log n) | O(log n) | O(n) | No |
| Segment tree | O(log n) | O(log n) | 2n | Yes |

## Common Mistakes to Watch Out For

1. **Using 0-based indices inside Fenwick tree loops**: `i = 0` causes `0 & -0 == 0` and loops forever. Always shift external 0-based `idx` to `idx + 1`.
2. **Off-by-one in range sum**: `prefix(right + 1) - prefix(left + 1)` accidentally drops `values[left]`. Use `prefix(right + 1) - prefix(left)`.
3. **Forgetting `+ 1` on `hi` in iterative segment tree queries**: Because `while lo < hi:` is half-open `[lo, hi)`, forgetting `+ 1` skips `values[right]`.
4. **Counting equal pairs as inversions**: Inversions require *strict* `nums[i] > nums[j]`, so subtract `prefix(ranks[x])` (count `<= x`), not `prefix(ranks[x] - 1)`.

## ポイント要約（日本語）

- **木による O(log n) 化**：一点更新と区間クエリが混在する問題では、静的累積和（更新 O(n)）では遅すぎる。フェニック木やセグメント木なら更新もクエリも **O(log n)** で処理できる。
- **フェニック木（BIT）**：1始まりの配列を使い、最下位ビット **`i & -i`** で更新時は上（`i += i & -i`）、累積和クエリ時は下（`k -= k & -k`）へたどる。区間和は `prefix(right + 1) - prefix(left)`。
- **反復型セグメント木**：`min` のような**可逆でない演算**にはサイズ `2n` のセグメント木を使う。閉区間 `[left, right]` のクエリは半開区間 **`[left + n, right + n + 1)`** に変換し、奇数境界のノードを集約しながら親へ登る。
- **座標圧縮＋BITによる転倒数**：重複を除去してソートした値に `1..m` の順位を割り当て、左から順に `seen - prefix(rank)` を足し込めば、負数や巨大整数を含んでも **O(n log n)** で転倒数を求められる。
