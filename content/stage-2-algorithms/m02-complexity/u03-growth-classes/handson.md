# Hands-on: Measuring growth classes and branching call trees

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Leaves vs. total calls in a `2ⁿ` choice tree

Save this script as `growth_lab.py` and run `python3 growth_lab.py`:

```python
import math

def settings_count(n):
    calls, leaves = 0, 0
    def visit(i):
        nonlocal calls, leaves
        calls += 1
        if i == n:
            leaves += 1
            return
        visit(i + 1)
        visit(i + 1)
    visit(0)
    return leaves, calls

for n in (0, 1, 2, 3, 4, 10):
    leaves, calls = settings_count(n)
    print(f"n={n:<2} n^2={n*n:<3} 2^n_leaves={leaves:<4} total_calls={calls:<4} n!={math.factorial(n)}")
```

Expected output:

```text
n=0  n^2=0   2^n_leaves=1    total_calls=1    n!=1
n=1  n^2=1   2^n_leaves=2    total_calls=3    n!=1
n=2  n^2=4   2^n_leaves=4    total_calls=7    n!=2
n=3  n^2=9   2^n_leaves=8    total_calls=15   n!=6
n=4  n^2=16  2^n_leaves=16   total_calls=31   n!=24
n=10 n^2=100 2^n_leaves=1024 total_calls=2047 n!=3628800
```

Notice two traps visible in this table:
- At `n = 4`, `n²` and `2ⁿ` leaves are both `16`, yet by `n = 10`, `2ⁿ` is already 10× larger (`1024` vs `100`).
- Every time `n` increases by `1`, `leaves` doubles (`2ⁿ`) and `total_calls` equals `2^(n+1) - 1`.

## 2. Counting outcomes (`O(n)`) vs. listing orders (`O(n!)`)

Run this CLI check to compare computing the count `n!` (`n` multiplications) against generating every permutation (`itertools.permutations`):

```bash
python3 -c '
import itertools, math

def count_orders(n):
    total, ops = 1, 0
    for k in range(2, n + 1):
        total *= k
        ops += 1
    return total, ops

for n in (0, 4, 6):
    total, ops = count_orders(n)
    listed = sum(1 for _ in itertools.permutations(range(n)))
    print(f"n={n}: count_ops={ops}, permutations_emitted={listed}, match={total == listed}")
'
```

Expected output:

```text
n=0: count_ops=0, permutations_emitted=1, match=True
n=4: count_ops=3, permutations_emitted=24, match=True
n=6: count_ops=5, permutations_emitted=720, match=True
```

## セルフチェック（日本語）

- [ ] `n = 4` で `n² == 2ⁿ == 16` だったのに、`n = 10` で `2ⁿ` や `n!` が一気に引き離すことを実測で確認した。
- [ ] 二分木探索の総呼び出し回数が葉の数 `2ⁿ` だけでなく `2^(n+1) - 1` になることを確認した。
- [ ] `n!` を数値計算する処理（`O(n)`）と全順列を生成する処理（`O(n!)`）のコスト差、および `n = 0` の結果（`1` 通り）を確認した。
