# Measuring cost: Big-O

A library needs to check a list of returned books. Will the work still fit in one day if the list gets ten times longer? Let `n` be the number of books, and count one check as one step using the same rule for every input size.

## Mental model

Big-O describes the **shape of the workload curve** as `n` grows large, ignoring flat setup fees and constant multipliers. Think of it as sorting algorithms into growth buckets (`O(1)`, `O(n)`, `O(n²)`) so you can predict what happens when data grows 10× or 1,000×.

| Checks | Tight growth class | At `n = 10` | At `n = 100` | When `n` doubles |
| --- | --- | --- | --- | --- |
| `7` | `O(1)` | 7 | 7 | Same |
| `3n + 7` | `O(n)` | 37 | 307 | Close to 2× at large `n` |
| `n × n` | `O(n²)` | 100 | 10,000 | 4× as many |

```text
Sequential passes (add):      [1..n] + [1..n]  -> 2n steps  -> O(n)
Nested loops (multiply):      for i in 1..n:
                                for j in 1..n: -> n × n     -> O(n²)
```

## Worked trace

Suppose we count unique pairs among `n = 4` books (`i < j`):

- `i = 0`: checks `j = 1, 2, 3` -> 3 checks
- `i = 1`: checks `j = 2, 3` -> 2 checks
- `i = 2`: checks `j = 3` -> 1 check
- `i = 3`: 0 checks

Total = `3 + 2 + 1 = 6 = n(n - 1) / 2`. Expanding gives `0.5n² - 0.5n`. Drop the `0.5` factor and smaller `-0.5n` term: the tight class is `O(n²)`. If a loop instead compares `a` returns against `b` shelf records, the outer pass costs `a` and the inner pass costs `a × b`, giving `O(a + a × b)`.

## Common mistakes and edge cases

- **Keeping constant factors:** Write `O(n)`, not `O(3n)` or `O(n / 2)`.
- **Misreading fixed inner loops:** `for j in range(3)` inside a loop over `n` does `3n` steps—still `O(n)`, not `O(n²)`.
- **Merging unrelated inputs:** Two different lists of lengths `a` and `b` give `O(a + b)` or `O(a × b)`, not `O(n²)`.
- **Edge cases (`n = 0`, `n = 1`):** Big-O describes scaling for large `n`, though your code must still handle empty or single-item inputs cleanly (`pair_checks(1) == 0`).

## Interview takeaway

Always state what `n` represents first. Combine sequential phases by keeping the dominant term, multiply costs only when an inner loop scales with an input, and drop constant factors.

## ポイント要約（日本語）

- **Big-O は増加率のクラス**：入力サイズ `n` が増えたときの処理回数の増え方（上界）を表し、定数倍（`3n` の `3`）や定数項（`+ 7`）は無視する。
- **加算と乗算の見分け方**：直列に並ぶループは足し算（支配的な項だけ残す）、外側ごとに繰り返す入れ子ループは掛け算（異なる入力なら `O(a + a × b)`）。
- **境界条件**：`n = 0` や `n = 1` ではコスト 0 でも、スケーリングの議論では大きな `n` の振る舞いで分類する。
