# Deques: both ends in O(1)

A **deque** supports `O(1)` pushes and pops at both the left and right ends—ideal for tracking a sliding view of a stream.

## Mental model

A deque can be built with a ring buffer or Python's `collections.deque`. For sliding-window maxima, keep a **monotonic deque** of **indices** whose values decrease from left to right: the leftmost index is always the current window's peak.

```text
Window [3..5] over loads = [4, 7, 9, 5, 6, 3] (k = 3):
  left  [index 2: load 9] [index 4: load 6]  right
         └─ expired once window start reaches 3 -> popleft()
```

| Operation | Python `list` | `collections.deque` / Ring deque |
|---|---|---|
| `append` / `pop` (right) | `O(1)` amortized | `O(1)` |
| `appendleft` / `popleft` (left) | `O(n)` (shifts) | `O(1)` |
| Random index `d[i]` | `O(1)` | `O(n)` (`deque`) / `O(1)` (ring) |

## Worked trace: Sliding Window Maximum (`k = 3`, `nums = [4, 7, 9, 5, 6]`)

1. `i = 0 (4)`: `dq = [0]`.
2. `i = 1 (7)`: `4 <= 7` → pop `0`, push `1` → `dq = [1]`.
3. `i = 2 (9)`: `7 <= 9` → pop `1`, push `2` → `dq = [2]`. Window `[0..2]` peak is `9`.
4. `i = 3 (5)`: `9 > 5` → push `3` → `dq = [2, 3]`. Window `[1..3]` peak is `9`.
5. `i = 4 (6)`: `5 <= 6` → pop `3`, push `4` → `dq = [2, 4]`. Window start is `2`, so `2` is valid → peak `9`.
6. At `i = 5`: window start becomes `3`, so `dq[0] = 2 < 3` expires via `popleft()`.

Each index is pushed and popped at most once, giving `O(n)` total time.

## Common mistakes & edge cases

- **Storing values instead of indices**: values cannot tell you when an item exits the window (`dq[0] <= i - k`).
- **Using `<` instead of `<=` on right pops**: popping `<=` discards stale duplicate peaks so only the newest index remains.
- **Recording before `i >= k - 1`**: wait until the first full window of size `k` forms.

## Interview pattern takeaway

Any problem asking for **every sliding window's max or min** (Sliding Window Maximum) uses a monotonic `deque` of indices for `O(n)` time instead of `O(n log k)` with a heap.

## Model answer

I drop indexes from the left when they leave the window. A larger new value stays in the window longer, so I drop weaker values from the right. The leftmost candidate now gives the peak.

## ポイント要約（日本語）

- **両端キュー（deque）**は左端・右端の両方を `O(1)` で操作できます（`list.pop(0)` は `O(n)`）。
- 移動窓の最大値では**インデックス**を単調減少に並べ、範囲外になった左端を `popleft()`、新要素以下の右端候補を `pop()` で除きます。
- 各インデックスは最大1回ずつしか出し入れされないため、走査全体は `O(n)` で完了します。
