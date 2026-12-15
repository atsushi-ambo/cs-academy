# Hands-on · compare vector clocks in Python

This is optional. Run Python 3 in your terminal to test causal vs concurrent vector clock pairs.

```sh
python3 -c '
def cmp_vc(a, b):
    keys = set(a) | set(b)
    a_lt = any(a.get(k, 0) < b.get(k, 0) for k in keys)
    b_lt = any(b.get(k, 0) < a.get(k, 0) for k in keys)
    if a_lt and b_lt: return "concurrent"
    if a_lt: return "before"
    if b_lt: return "after"
    return "equal"

print(cmp_vc({"n1": 1}, {"n1": 2}))
print(cmp_vc({"n1": 2, "n2": 1}, {"n1": 1, "n2": 2}))
'
```

Expect `before` followed by `concurrent`.

- [ ] Run the snippet and verify both outputs.
- [ ] Merge the two concurrent clocks by taking `max` per node and confirm the merged clock is `after` both inputs.
