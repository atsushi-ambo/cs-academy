# Complexity classes: constant, log, linear, polynomial, exponential, factorial

The size `n` may be the number of files or choices. Knowing the six core growth classes lets you see whether an algorithm scales to millions of items or stalls by `n = 25`.

## Mental model

Each class reflects a **structure of work**: indexing a slot (`O(1)`), halving (`O(log n)`), one pass (`O(n)`), nested loops (`O(n^k)`), binary choices (`O(2ⁿ)`), or all orderings (`O(n!)`).

| Class | Growth | `n = 4` | `n = 10` | `n = 20` | Mechanism |
| --- | --- | --- | --- | --- | --- |
| Constant | `O(1)` | 1 | 1 | 1 | Read one array slot |
| Logarithmic | `O(log n)` | 2 | 3 | 4 | Halve until size 1 |
| Linear | `O(n)` | 4 | 10 | 20 | Check each item once |
| Polynomial | `O(n²)` | 16 | 100 | 400 | Choose two slots |
| Exponential | `O(2ⁿ)` | 16 | 1,024 | 1,048,576 | Yes/no switch per item |
| Factorial | `O(n!)` | 24 | 3,628,800 | `2.4 × 10¹⁸` | Try every order |

```text
Binary choice tree for 3 switches (2³ = 8 leaves):
            []
         /      \
       [0]      [1]         <- switch 1 (2 calls)
      /  \     /   \
    00   01   10    11      <- switch 2 (4 calls)
   / \   / \  / \   / \
  000 001 ...      110 111  <- switch 3 (8 finished leaves)
```

## Worked trace

Trace `settings(3)` choosing `0` or `1` per switch:

- Depth 0..3 produces `1 + 2 + 4 + 8 = 15 = 2⁴ - 1` total calls and `8` leaves (`O(2ⁿ)`).
- By contrast, **computing the count** `2 ** n` or `n!` in a loop takes `O(n)` multiplications to produce one number (`3,628,800`), whereas **listing** every permutation takes `O(n!)` work.

## Common mistakes and edge cases

- **Counting vs. listing:** Computing `n!` takes `O(n)` steps; generating all `n!` permutations takes `O(n!)`.
- **Confusing `n²` and `2ⁿ`:** Both equal 16 at `n = 4`; by `n = 20`, `2ⁿ` is over 2,600× larger.
- **Counting only leaves:** Internal nodes add `2ⁿ - 1` calls, keeping total work `O(2ⁿ)`.
- **Edge case (`n = 0`):** Empty input still has `2⁰ = 1` empty setting and `0! = 1` empty order.

## Interview takeaway

Spot the cliff between polynomial (`n^k`) and exponential/factorial (`2^n`, `n!`): once `n > 20`, brute-force branching needs pruning, memoization, or a polynomial insight.

## ポイント要約（日本語）

- **6つの計算量クラス**：`O(1)`・`O(log n)`・`O(n)`・`O(n^k)` と、指数 `O(2ⁿ)`・階乗 `O(n!)` の間には急激な壁がある。
- **計算と全列挙の違い**：`n!` の値を求めるだけなら `O(n)` だが、全順列を生成する処理は `O(n!)` かかる。
- **境界条件**：`n = 0` でも空の設定・空の順列は 1 通り（`2⁰ = 1`, `0! = 1`）ある。
