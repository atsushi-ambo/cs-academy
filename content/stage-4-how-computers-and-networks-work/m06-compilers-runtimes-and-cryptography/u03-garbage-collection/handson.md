# Hands-on

Save this script as `gc_demo.py` in a scratch directory and run `python3 gc_demo.py`.

```python
heap = {
    "app": ["cfg"],
    "cfg": [],
    "tmp": [],
    "cyc1": ["cyc2"],
    "cyc2": ["cyc1", "payload"],
    "payload": [],
}
roots = ["app"]

# Mark-and-sweep
live = {r for r in roots if r in heap}
stack = list(live)
while stack:
    u = stack.pop()
    for v in heap[u]:
        if v in heap and v not in live:
            live.add(v)
            stack.append(v)

# Pure reference counting
rc = {k: 0 for k in heap}
for r in roots:
    if r in rc:
        rc[r] += 1
for vs in heap.values():
    for v in vs:
        if v in rc:
            rc[v] += 1
freed = set()
zero = [k for k, c in rc.items() if c == 0]
while zero:
    u = zero.pop()
    freed.add(u)
    for v in heap[u]:
        if v in rc:
            rc[v] -= 1
            if rc[v] == 0:
                zero.append(v)

leaked = sorted((set(heap) - live) - freed)
print("live:", sorted(live), "leaked:", leaked)
```

Expected output

```text
live: ['app', 'cfg'] leaked: ['cyc1', 'cyc2', 'payload']
```

Remove `"cyc1"` from `heap["cyc2"]` and confirm `leaked` becomes `[]`.
