# Hands-on

Save this script as `dsu_demo.py` in a scratch directory and run `python3 dsu_demo.py`.

```python
parent = list(range(5))

def find(x):
    if parent[x] != x:
        parent[x] = find(parent[x])
    return parent[x]

components = 5
for u, v in [(0, 1), (1, 2), (3, 4), (0, 2)]:
    ru, rv = find(u), find(v)
    if ru != rv:
        parent[rv] = ru
        components -= 1

print(components, [find(i) for i in range(5)])
```

Expected output

```text
2 [0, 0, 0, 3, 3]
```

Add `(2, 4)` to the edge list and observe `components` drop to `1`.
