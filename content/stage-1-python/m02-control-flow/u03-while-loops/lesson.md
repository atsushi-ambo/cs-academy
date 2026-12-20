# while loops

## Why & mental model

Use `while` when a condition—not a fixed item count—decides whether another round is needed, such as polling a server until it is ready or a retry **budget** runs out. Think of `while` as a **test -> work -> update** gate evaluated at the **top** of every round: if the condition starts `False`, the body runs zero times.

## Diagram and control flow

```text
budget before test:    2  --->  1  --->  0
condition (budget>0): yes      yes      no  (exit without running body)
```

| Construct | Effect | Best used when | Bug risk |
| --- | --- | --- | --- |
| `while cond:` | Loops while `cond` is truthy | Unknown iteration count | Infinite loop if `cond` never flips |
| `break` | Exits loop immediately | Success/target reached early | Skipping post-body logic |
| `continue` | Jumps to next top test | Skipping one round | Skipping the update -> infinite loop |

## Worked step-by-step trace

Trace this loop starting with `left = 3`:

```python
left = 3
while left > 0:
    left -= 1
    if left == 1:
        break
print(left)  # 1
```

| Round | `left` at test | `left > 0`? | After `left -= 1` | `left == 1`? | Action |
| --- | --- | --- | --- | --- | --- |
| 1 | `3` | `True` | `2` | `False` | Next round |
| 2 | `2` | `True` | `1` | `True` | `break` exits loop |
| After | — | — | `1` | — | Prints `1` |

`break` exits early before `left` reaches `0`, preserving the unused budget (`1`).

## Common mistakes & edge cases

- **Zero initial budget**: when `budget = 0`, `while budget > 0` is `False` immediately—zero checks run.
- **Updating after `continue`**: placing `index += 1` after `continue` skips the update whenever `continue` runs, creating an infinite loop. Always update state *before* `continue`.
- **Unbounded `while True`**: without a max-retry counter or timeout, a stalled dependency hangs forever.
- **Boundary `>` vs `>=`**: `while left >= 0` runs an extra round at `0` and leaves `left = -1`.

## Practical & interview takeaway

Production clients pair `while` with a retry budget and backoff. In coding interviews, `while` drives **two-pointer** (`while l < r`) and **binary search** (`while lo <= hi`) solutions—always verify what moves strictly toward termination on every branch.

## ポイント要約（日本語）

- `while` は毎回の**先頭で条件を判定**するため、`budget = 0` なら本体は1回も実行されない。
- 無限ループを防ぐため、条件を動かす更新処理は `continue` より**前**に書く。
- `break` で条件が真のままでも即座に抜けられ、リトライ上限や面接の二分探索で頻出する。
