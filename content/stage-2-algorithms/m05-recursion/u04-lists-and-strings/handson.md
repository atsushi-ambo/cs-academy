# Hands-on: Index recursion, palindromes, and avoiding mutable defaults

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Sum by index and two-pointer palindrome checks

Save this script as `seq_recursion.py` and run `python3 seq_recursion.py`:

```python
def sum_index(xs, i=0):
    print(f"sum_index(i={i})")
    if i == len(xs):
        return 0
    return xs[i] + sum_index(xs, i + 1)

def is_pal(s, left=0, right=None):
    if right is None:
        right = len(s) - 1
    if left >= right:
        return True
    if s[left] != s[right]:
        return False
    return is_pal(s, left + 1, right - 1)

print("total:", sum_index([4, 8, 3]))
print("empty sum:", sum_index([]))
for s in ("", "a", "abba", "radar", "abca"):
    print(f"is_pal({s!r}) -> {is_pal(s)}")
```

Expected output:

```text
sum_index(i=0)
sum_index(i=1)
sum_index(i=2)
sum_index(i=3)
total: 15
sum_index(i=0)
empty sum: 0
is_pal('') -> True
is_pal('a') -> True
is_pal('abba') -> True
is_pal('radar') -> True
is_pal('abca') -> False
```

Notice `left >= right` stops cleanly on both odd-length (`left == right` at center `'d'` in `'radar'`) and even-length / empty strings (`left > right`).

## 2. Flattening nested lists and the mutable-default bug

Run this CLI check to reproduce the `out=[]` default-list bug and compare it with `out=None`:

```bash
python3 -c '
def bad_flat(batch, out=[]):
    for x in batch:
        if isinstance(x, list): bad_flat(x, out)
        else: out.append(x)
    return out

def good_flat(batch, out=None):
    if out is None:
        out = []
    for x in batch:
        if isinstance(x, list): good_flat(x, out)
        else: out.append(x)
    return out

print("bad call 1:", bad_flat([1, [2]]))
print("bad call 2:", bad_flat([3]))
print("good call 1:", good_flat([[8], [], 2, [6, []]]))
print("good call 2:", good_flat([3]))
'
```

Expected output:

```text
bad call 1: [1, 2]
bad call 2: [1, 2, 3]
good call 1: [8, 2, 6]
good call 2: [3]
```

## セルフチェック（日本語）

- [ ] スライスを作らず添字 `i` だけを進めてリストを合計でき、空リストで `0` が返ることを確認した。
- [ ] 回文判定で偶数長・奇数長・1文字・空文字のすべてが `left >= right` で正しく止まることを確認した。
- [ ] デフォルト引数 `out=[]` が呼び出し間で共有されて結果が漏れるバグと、`out=None` による修正を確認した。
