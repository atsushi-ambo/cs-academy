# Hands-on: Rewriting tail calls, explicit stacks, and DP loops

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Tail recursion -> `while` loop and explicit stack order

Save this script as `loops_lab.py` and run `python3 loops_lab.py`:

```python
def bytes_loop(n, total=0):
    while n > 0:
        total += n
        n -= 1
    return total

def unpack_stack(batch, reverse_children=True):
    pending, out = [batch], []
    while pending:
        item = pending.pop()
        if isinstance(item, list):
            children = reversed(item) if reverse_children else item
            for child in children:
                pending.append(child)
        else:
            out.append(item)
    return out

print("bytes_loop(5000):", bytes_loop(5000))
print("wrong order (no reversed):", unpack_stack(["a", ["b", "c"], "d"], False))
print("right order (reversed):   ", unpack_stack(["a", ["b", "c"], "d"], True))
print("empty nested:", unpack_stack([[], [[]]]))
```

Expected output:

```text
bytes_loop(5000): 12502500
wrong order (no reversed): ['d', 'c', 'b', 'a']
right order (reversed):    ['a', 'b', 'c', 'd']
empty nested: []
```

Notice `bytes_loop(5000)` runs effortlessly past Python's `1000`-frame recursion limit, and `reversed(item)` is essential because `pending.pop()` removes from the **right** end (LIFO).

## 2. Deep nesting and replacing branching recursion with a two-variable loop

Run this CLI check to verify (a) an explicit stack flattens a list nested `2,000` levels deep without `RecursionError`, and (b) a two-variable loop beats branching recursion for stairs:

```bash
python3 -c '
import time

deep = "leaf"
for _ in range(2000):
    deep = [deep]

pending, out = [deep], []
while pending:
    x = pending.pop()
    if isinstance(x, list):
        for c in reversed(x): pending.append(c)
    else:
        out.append(x)
print("flattened depth-2000:", out)

def stairs_rec(n):
    return 1 if n <= 1 else stairs_rec(n - 1) + stairs_rec(n - 2)

def stairs_loop(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a

t0 = time.perf_counter()
r = stairs_rec(28)
t1 = time.perf_counter()
l = stairs_loop(28)
t2 = time.perf_counter()
print(f"n=28 match={r == l} val={l} rec={(t1-t0)*1000:.2f}ms loop={(t2-t1)*1000:.4f}ms")
print("stairs_loop(0, 1, 100):", stairs_loop(0), stairs_loop(1), stairs_loop(100))
'
```

Expected output (timings vary slightly by machine, while values and speed gap match):

```text
flattened depth-2000: ['leaf']
n=28 match=True val=514229 rec=...ms loop=...ms
stairs_loop(0, 1, 100): 1 1 573147844013817084101
```

## セルフチェック（日本語）

- [ ] 末尾再帰を `while` ループに書き換えることで `n = 5000` でも `RecursionError` を避けられることを確認した。
- [ ] 明示的スタックで元の順序を保つには、子要素を `reversed(...)` で逆順に積む必要があることを実験で確認した。
- [ ] 深さ 2,000 の入れ子リストや `stairs_loop(100)` が反復なら一瞬・安全に計算できることを確かめた。
