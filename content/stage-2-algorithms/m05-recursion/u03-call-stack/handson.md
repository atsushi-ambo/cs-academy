# Hands-on: Call stack frames, RecursionError, and halving depth

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Frame order, `sys.getrecursionlimit()`, and `RecursionError`

Save this script as `stack_lab.py` and run `python3 stack_lab.py`:

```python
import sys

def audit(n):
    print("enter", n)
    if n == 0:
        print("base", 0)
        return
    audit(n - 1)
    print("exit", n)

audit(2)

def descend(n):
    if n == 0:
        return "done"
    return descend(n - 1)

print("limit:", sys.getrecursionlimit())
try:
    descend(sys.getrecursionlimit() + 10)
except RecursionError:
    print("descend hit RecursionError")
```

Expected output (default limit is usually `1000`):

```text
enter 2
enter 1
enter 0
base 0
exit 1
exit 2
limit: 1000
descend hit RecursionError
```

Notice that `descend` is a **tail call** (nothing runs after `return descend(n - 1)`), yet Python still hits `RecursionError` because it keeps every frame.

## 2. Cutting stack depth from `O(n)` to `O(log n)` by halving

Run this CLI experiment to compare `fast_pow(3, n)` at `n = 0, 5, 1000` and observe the danger of calling `fast_pow(b, n // 2)` twice:

```bash
python3 -c '
def fast_pow(base, n, depth=1):
    if n == 0:
        return 1, depth
    half, max_d = fast_pow(base, n // 2, depth + 1)
    ans = half * half if n % 2 == 0 else half * half * base
    return ans, max_d

for exp in (0, 5, 1000):
    val, d = fast_pow(3, exp)
    print(f"fast_pow(3, {exp}): digits={len(str(val))}, peak_depth={d}")

calls = 0
def double_branch_pow(base, n):
    global calls
    calls += 1
    if n == 0:
        return 1
    return double_branch_pow(base, n // 2) * double_branch_pow(base, n // 2) * (base if n % 2 else 1)

double_branch_pow(3, 1000)
print("buggy double-call count for n=1000:", calls)
'
```

Expected output:

```text
fast_pow(3, 0): digits=1, peak_depth=1
fast_pow(3, 5): digits=3, peak_depth=4
fast_pow(3, 1000): digits=478, peak_depth=11
buggy double-call count for n=1000: 2047
```

Storing `half` once computes `3 ** 1000` in **11 frames** and **11 calls**, while calling `n // 2` twice balloons to **2,047 calls**!

## セルフチェック（日本語）

- [ ] `audit(2)` の出力で、再帰前の処理が `2 -> 1 -> 0`、再帰後の処理が `exit 1 -> exit 2` の逆順で動くことを確認した。
- [ ] Python では末尾再帰でも `sys.getrecursionlimit()` を超えると `RecursionError` になることを実験で確かめた。
- [ ] `fast_pow(3, 1000)` が深さ `11` で計算できること、および `n // 2` を 2 回呼ぶと総呼び出し回数が `2047` 回へ膨らむことを確認した。
