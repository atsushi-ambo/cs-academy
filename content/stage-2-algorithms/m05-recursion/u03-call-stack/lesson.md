# The call stack: how recursion runs, and recursion depth

## Mental model: frames waiting on a stack

Every active call gets a **frame** on the **call stack** holding its local variables and return point. Because the newest call finishes first (LIFO), code *before* the recursive call runs on the way down, while code *after* it waits until the inner call returns.

```text
Call stack (audit(2)):               Active frames at peak:
  enter 2 -> audit(2)                [ n=2, paused at audit(1) ]
    enter 1 -> audit(1)              [ n=1, paused at audit(0) ]
      base 0  -> audit(0) returns    [ n=0, returns            ]
    exit 1  <- audit(1) resumes
  exit 2  <- audit(2) resumes
```

## Depth, RecursionError, and tail calls

`sys.getrecursionlimit()` (typically 1,000) caps stack depth. **Python does not perform tail-call elimination**: even a recursive call on the last line pushes a new frame, so linear chains hit `RecursionError`.

```python
import sys

def descend(n):
    if n == 0:
        return "done"
    return descend(n - 1)

try:
    print(descend(sys.getrecursionlimit() + 10))
except RecursionError:
    print("too deep")   # prints: too deep
```

## Worked trace: cutting depth by halving

Instead of `n` frames (`O(n)`), halve the exponent at each step (`O(log n)`):

```python
def fast_pow(base, n):
    if n == 0:
        return 1
    half = fast_pow(base, n // 2)
    return half * half if n % 2 == 0 else half * half * base
```

Trace `fast_pow(3, 5)`:
1. `n = 5` (odd) waits for `fast_pow(3, 2)`.
2. `n = 2` (even) waits for `fast_pow(3, 1)`.
3. `n = 1` (odd) waits for `fast_pow(3, 0)` -> returns `1`.
4. Unwinding: `1*1*3 = 3` (`n=1`) -> `3*3 = 9` (`n=2`) -> `9*9*3 = 243` (`n=5`).
Peak depth is 4 frames (only 11 frames for `n = 1,000`!).

## Common mistakes and edge cases

- **Calling `fast_pow(b, n // 2)` twice:** Keeps `O(log n)` depth but explodes total calls to `O(n)`. Store `half` once.
- **Expecting tail-call optimization:** Deep linear chains (`n > 1000`) need a loop in Python.
- **Unreachable base case:** Recursing with `n + 1` or skipping `0` triggers `RecursionError` immediately.

## Interview takeaway

Separate **stack depth** (space) from **total calls** (time). Halving once per call gives `O(log n)` depth and time, whereas linear chains over large `n` belong in a loop.

## ポイント要約（日本語）

- **LIFO の呼び出しスタック**：再帰の前の処理は往路、後の処理は復路で動く。エラー時の traceback に待機フレームが並ぶ。
- **末尾再帰最適化はない**：Python では末尾呼び出しでもフレームが積まれ、`sys.getrecursionlimit()` を超えると `RecursionError` になる。
- **半減で深さを削減**：`n // 2` を1回だけ計算して `half` に保存すれば、深さも呼び出し回数も `O(log n)` に抑えられる。
