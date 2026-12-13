# Hands-on · simulate 2PL deadlocks and SSI conflict chains

This is optional. Run a small Python script in your terminal to test a wait-for deadlock cycle and an SSI dangerous structure.

```sh
python3 - <<'EOF'
wait_for = {"T1": ["T2"], "T2": ["T3"], "T3": ["T1"]}
visiting, visited = set(), set()

def dfs(node):
    if node in visiting:
        return True
    if node in visited:
        return False
    visiting.add(node)
    if any(dfs(n) for n in wait_for.get(node, [])):
        return True
    visiting.remove(node)
    visited.add(node)
    return False

print("2PL deadlock:", any(dfs(n) for n in wait_for))

rw_edges = [("T1", "T2"), ("T2", "T1")]
has_out = {u for u, v in rw_edges if u != v}
print("SSI abort:", any(v in has_out for u, v in rw_edges if u != v))
EOF
```

Expect:

```text
2PL deadlock: True
SSI abort: True
```

- [ ] Run the script and confirm both `2PL deadlock` and `SSI abort` print `True`.
- [ ] Remove `"T3": ["T1"]` from `wait_for` and verify `2PL deadlock` becomes `False`.
- [ ] Change `rw_edges` to `[("T1", "T2")]` (a single rw-edge) and confirm `SSI abort` becomes `False`.
