# Thinking recursively

## Mental model: a small job plus a smaller copy

A print queue sends `n` pages, then `n - 1`, down to one page. A loop adds each batch forward; a **recursive function** solves one piece (`n`) and trusts a recursive call (`pages(n - 1)`) to solve the strictly smaller remainder, stopping at a **base case**.

```python
def pages(n):
    if n == 0:        # base case: nothing left to print
        return 0
    return n + pages(n - 1)

print(pages(3))       # 6
```

## Call and return diagrams

Single linear chain (`pages(3)`):

```text
calls (down):  pages(3) -> pages(2) -> pages(1) -> pages(0)
returns (up):  6        <- 3        <- 1        <- 0
```

Two-branch recursion (`ways(n) = ways(n-1) + ways(n-2)` for stairs):

```text
                ways(3)
               /       \
          ways(2)     ways(1)   <-- ways(1) appears twice!
          /     \
      ways(1)  ways(0)
```

## Worked trace

Trace `pages(3)` step by step:

1. `pages(3)` checks `3 == 0` (False), pauses at `3 + pages(2)`.
2. `pages(2)` pauses at `2 + pages(1)`.
3. `pages(1)` pauses at `1 + pages(0)`.
4. `pages(0)` hits `n == 0` and returns `0`.
5. `pages(1)` resumes: `1 + 0 = 1`, returns `1`.
6. `pages(2)` resumes: `2 + 1 = 3`, returns `3`.
7. `pages(3)` resumes: `3 + 3 = 6`, returns `6`.

Notice the **identity value** in the base case: summing uses `0` (`x + 0 = x`), whereas multiplying (`factorial(n)`) must return `1` (`x * 1 = x`) because returning `0` would wipe out the whole product!

## Common mistakes and edge cases

- **Forgetting `return`:** Writing `pages(n - 1)` without `return` returns `None`, causing `TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'`.
- **Wrong base value:** Returning `0` at `n == 0` in `factorial(n)` turns every answer into `0`.
- **Missing or unreachable base case:** Always check the base case *before* recursing, and ensure every recursive call moves closer to it (`n < 0` with `if n == 0` will run forever into `RecursionError`).
- **Hidden repeated work:** Two branches (`ways(n - 1) + ways(n - 2)`) recompute identical subproblems exponentially unless cached.

## Interview takeaway

Every sound recursion has three parts: (1) a base case returning the identity value, (2) a strictly smaller subproblem, and (3) a `return` combining the current work with the subproblem's result. When a frame makes two+ calls, sketch the tree to check for repeated work.

## ポイント要約（日本語）

- **再帰の3要素**：①止める条件（ベースケース）と適切な初期値（足し算は `0`、掛け算は `1`）、②必ず小さくなる引数、③結果を `return` で呼び出し元へ返すこと。
- **往路と復路**：呼び出しは下へ積み上がり、ベースケースに到達してから順番に戻り値を足し・掛けながら戻る。
- **分岐と重複計算**：1回の呼び出しで2回以上再帰すると木構造になり、`ways(1)` のように同じ計算を何度も繰り返して計算量が爆発することがある。
