# Hands-on: Comparing O(n), O(n log n), and O(n²) with counts and timings

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Operation counts across `n = 0..1024`

Save this script as `compare_costs.py` and run `python3 compare_costs.py`:

```python
import time

def round_visits(n):
    if n <= 1:
        return 0
    total, size = 0, n
    while size > 1:
        total += n
        size //= 2
    return total

for n in (0, 1, 4, 8, 10, 16, 1024):
    print(f"n={n:<4} linear={n:<4} n_log_n={round_visits(n):<5} quad={n * n}")
```

Expected output:

```text
n=0    linear=0    n_log_n=0     quad=0
n=1    linear=1    n_log_n=0     quad=1
n=4    linear=4    n_log_n=8     quad=16
n=8    linear=8    n_log_n=24    quad=64
n=10   linear=10   n_log_n=30    quad=100
n=16   linear=16   n_log_n=64    quad=256
n=1024 linear=1024 n_log_n=10240 quad=1048576
```

At `n = 1024`, `O(n²)` already does over 100× more work than `O(n log n)`. Also note odd size `n = 10` does `3` halving levels (`10 -> 5 -> 2 -> 1`), giving `30` visits, while `n = 0` and `n = 1` do `0` halvings.

## 2. Wall-clock timings with `time.perf_counter()`

Run this benchmark to see why setup noise hides growth at small `n` (`n = 20`), while scaling appears clearly at `n = 500, 1000, 2000`:

```bash
python3 -c '
import time

def bench(fn, n):
    t0 = time.perf_counter()
    fn(n)
    return (time.perf_counter() - t0) * 1000

def lin(n):
    s = 0
    for i in range(n): s += i
    return s

def nlogn(n):
    s, size = 0, n
    while size > 1:
        for i in range(n): s += i
        size //= 2
    return s

def quad(n):
    s = 0
    for i in range(n):
        for j in range(n): s += j
    return s

for n in (20, 500, 1000, 2000):
    print(f"n={n:<4} lin={bench(lin,n):.3f}ms nlogn={bench(nlogn,n):.3f}ms quad={bench(quad,n):.3f}ms")
'
```

Exact milliseconds vary by machine, but look at the ratios between `n = 1000` and `n = 2000`: `lin` roughly doubles (~2×), `nlogn` grows slightly over 2×, and `quad` jumps roughly 4×!

## セルフチェック（日本語）

- [ ] `n = 1024` で `O(n)`（1,024）・`O(n log n)`（10,240）・`O(n²)`（1,048,576）の差を数値で確認した。
- [ ] 小さい入力（`n = 20`）では計測誤差や定数オーバーヘッドで成長率が見えにくいことを実測で確認した。
- [ ] 奇数（`n = 10`）や境界値（`n = 0, 1`）での半減段数を確認した。
