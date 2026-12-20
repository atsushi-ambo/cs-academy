# Best, average, and worst cases

You scan a list of `n` delivery codes from left to right, stopping at the first match. For a fixed `n > 0`, different targets and item positions produce different costs.

## Mental model

Big-O tracks how cost scales with `n`, whereas **best, average, and worst case** compare different **inputs at the same `n`**. Think of `n` as the track length and the target's position as the weather: best is index 0, worst is missing or last, and average depends on an explicit traffic model.

| Case (fixed `n > 0`) | Checks | Condition |
| --- | --- | --- |
| Best | `1` | First item matches (early exit) |
| Worst | `n` | Last item matches, or none match |
| Average (uniform hit) | `(n + 1) / 2` | One match, each index equally likely |
| Average (all misses) | `n` | Every search misses |

```text
Checks for n = 4, codes = ["A", "B", "C", "D"]:
target "A" (idx 0): [#]          1 check   (best)
target "B" (idx 1): [# #]        2 checks
target "C" (idx 2): [# # #]      3 checks
target "D" (idx 3): [# # # #]    4 checks  (worst hit)
target "Z" (miss):  [# # # #]    4 checks  (worst miss)
```

## Worked trace

For `codes = ["A", "B", "C", "D"]` (`n = 4`):

1. **Model 1 (uniform hit):** Each of the 4 codes arrives with probability `1/4`.
   Average = `(1 + 2 + 3 + 4) / 4 = 2.5`, matching `(n + 1) / 2 = 2.5`.
2. **Model 2 (50% uniform hit, 50% miss):**
   Average = `0.5 × 2.5 + 0.5 × 4 = 3.25`.

The code and `n` did not change—only the input model changed.

## Common mistakes and edge cases

- **Losing early exit:** Looping over every item without returning/breaking on match forces every run to cost `n` checks.
- **Unstated average model:** Never give an average without stating the hit rate and position distribution.
- **Confusing best case with `n = 1`:** Best case means the best input arrangement at *arbitrary* `n`.
- **Edge case (`n = 0`):** On an empty list `[]`, zero checks occur in all cases.

## Interview takeaway

Big-O usually means worst-case cost. When discussing average case, state the probability model first and confirm your code preserves early exits.

## ポイント要約（日本語）

- **同一サイズ `n` でのコスト差**：最良（1回）・最悪（`n` 回）・平均は、入力サイズ `n` を固定したときの入力配置による違い。
- **平均にはモデルの明示が必須**：等確率ヒットなら `(n + 1) / 2` 回だが、失敗が多ければ `n` 回に近づく。前提条件を必ず添える。
- **早期終了と空リスト**：一致時点で即 `return` / `break` しないと最良ケースが失われる。`n = 0` では比較 0 回。
