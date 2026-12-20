# Hands-on: Tracing recursive calls, base cases, and branching

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Trace call descent and return ascent

Save this script as `recurse_trace.py` and run `python3 recurse_trace.py`:

```python
def pages_trace(n, depth=0):
    indent = "  " * depth
    print(f"{indent}enter pages({n})")
    if n == 0:
        print(f"{indent}return 0")
        return 0
    sub = pages_trace(n - 1, depth + 1)
    ans = n + sub
    print(f"{indent}return {ans}")
    return ans

print("result:", pages_trace(3))
```

Expected output:

```text
enter pages(3)
  enter pages(2)
    enter pages(1)
      enter pages(0)
      return 0
    return 1
  return 3
return 6
result: 6
```

Watch how `pages(3)` pauses while `pages(2)` runs, and each frame adds its own `n` only *after* the inner call returns.

## 2. Base-value pitfalls and repeated work in two branches

Run this CLI experiment to check (a) what happens when `factorial(0)` returns `0` instead of `1`, and (b) how many repeated calls `ways(n)` makes when branching:

```bash
python3 -c '
def bad_fact(n):
    return 0 if n == 0 else n * bad_fact(n - 1)

def good_fact(n):
    return 1 if n == 0 else n * good_fact(n - 1)

def ways(n, counts):
    counts[n] = counts.get(n, 0) + 1
    if n <= 1:
        return 1
    return ways(n - 1, counts) + ways(n - 2, counts)

print("bad_fact(4):", bad_fact(4), "good_fact(4):", good_fact(4))
c5 = {}
print("ways(5):", ways(5, c5), "total_calls:", sum(c5.values()), "per_n:", dict(sorted(c5.items())))
c10 = {}
ways(10, c10)
print("ways(10) total_calls:", sum(c10.values()))
'
```

Expected output:

```text
bad_fact(4): 0 good_fact(4): 24
ways(5): 8 total_calls: 15 per_n: {0: 3, 1: 5, 2: 3, 3: 2, 4: 1, 5: 1}
ways(10) total_calls: 177
```

For `ways(5)`, `ways(1)` alone is recomputed 5 times; by `n = 10`, total calls jump to `177`.

## セルフチェック（日本語）

- [ ] `pages_trace(3)` の出力から、呼び出し（往路）と戻り値計算（復路）の順番を確認した。
- [ ] 階乗のベースケースを `0` にすると積がすべて `0` になる（`1` が正しい）ことを実験で確かめた。
- [ ] 2分岐再帰 `ways(n)` で同じ引数（例：`ways(1)`）が何度も重複して呼ばれることをカウントで確認した。
