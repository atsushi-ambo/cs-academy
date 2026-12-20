# Monotonic stack

A **monotonic stack** holds **indices** whose values stay strictly increasing or decreasing from bottom to top; popping when the order breaks resolves waiting items in `O(n)` total time.

## Mental model

- **Monotonic decreasing stack**: a larger incoming `x` pops smaller waiting indices, giving each its **Next Greater Element** (e.g., Daily Temperatures).
- **Monotonic increasing stack**: a shorter bar `h` ends taller bars on the stack; each popped bar's widest rectangle is `height * (i - left_bound)`.

```text
Daily Temperatures, temps = [75, 71, 69, 72]:
  i=0..2 -> stack [0, 1, 2]  (75 > 71 > 69)
  i=3 (72): 72 > 69 -> pop 2 (wait 1); 72 > 71 -> pop 1 (wait 2);
            72 < 75 -> stop, push 3 -> stack [0, 3]
```

| Order (bottom → top) | Pop condition | Resolves | Classic problems |
|---|---|---|---|
| Decreasing | `nums[stack[-1]] < x` | Next greater element | Next Greater, Daily Temperatures |
| Increasing | `heights[stack[-1]] > h` | Nearest smaller left/right bars | Largest Rectangle in Histogram |

Every index is pushed once and popped at most once, so total work is **amortized `O(n)`**.

## Worked trace: Largest Rectangle in Histogram (`[2, 1, 5, 6, 2, 3]`)

Append sentinel `0` (`[2, 1, 5, 6, 2, 3, 0]`):
1. `i=0 (2)`: push `0` (`[0]`).
2. `i=1 (1)`: `2 > 1` → pop `0` (`h=2, left=0`, area `2*1=2`); push `1` (`[1]`).
3. `i=2 (5), i=3 (6)`: push `2, 3` (`[1, 2, 3]`).
4. `i=4 (2)`: pop `3` (`6*(4-3)=6`); pop `2` (`5*(4-2)=10`); push `4` (`[1, 4]`).
5. `i=5 (3)`: push `5`. `i=6 (0)` flushes `5 (3*1)`, `4 (2*4=8)`, `1 (1*6=6)`. Max area: `10`.

## Common mistakes & edge cases

- **Storing values instead of indices**: indices are required for spans (`i - prev_idx`) and widths (`i - left_bound`).
- **Leftover stack items**: initialize `ans` with `0`/`-1` for unresolved elements, or append a sentinel `0` to flush all histogram bars.
- **Duplicates (`<` vs `<=`)**: decide carefully whether equal values should pop or remain stacked.

## Interview pattern takeaway

Whenever a problem asks for the **next/previous greater or smaller element**, spans, or histogram areas, use a monotonic stack for `O(n)` time.

## ポイント要約（日本語）

- **単調スタック**は**インデックス**を単調減少／増加順に積み、順序を破る要素が来たときに `pop` して答えを確定します。
- 各要素の出し入れは最大1回ずつのため、二重ループでも全体で `O(n)` です。
- **Next Greater / Daily Temperatures** は単調減少、**ヒストグラム最大長方形**は単調増加＋末尾の番兵 `0` を使います。
