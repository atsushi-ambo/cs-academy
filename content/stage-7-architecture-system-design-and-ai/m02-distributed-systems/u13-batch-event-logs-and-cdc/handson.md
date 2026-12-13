# Hands-on · run a local partitioned log and CDC replay

This is optional. Run a small Python script in your terminal to route keyed events across partitions and replay CDC mutations into a derived view.

```sh
python3 - <<'EOF'
partitions = [[], []]
def append(key, event):
    pid = sum(ord(c) for c in key) % len(partitions)
    off = len(partitions[pid])
    partitions[pid].append((off, key, event))
    return pid, off

cdc = [
    {"op": "c", "key": "item:1", "after": {"price": 10}},
    {"op": "u", "key": "item:1", "after": {"price": 12}},
    {"op": "c", "key": "item:2", "after": {"price": 25}},
    {"op": "d", "key": "item:1", "after": None},
]

for ev in cdc:
    print("appended:", append(ev["key"], ev))

derived = {}
for part in partitions:
    for _, key, ev in part:
        if ev["op"] in ("c", "u"):
            derived[key] = ev["after"]
        elif ev["op"] == "d":
            derived.pop(key, None)
print("derived view:", derived)
EOF
```

Expect:

```text
appended: (1, 0)
appended: (1, 1)
appended: (0, 0)
appended: (1, 2)
derived view: {'item:2': {'price': 25}}
```

- [ ] Run the script and verify all three events for `item:1` land in partition `1` in order (`0, 1, 2`).
- [ ] Verify the derived view converges to `{'item:2': {'price': 25}}`.
- [ ] Explain what could go wrong if `item:1`'s create and delete events landed in *different* partitions.
