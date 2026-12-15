# Hands-on · simulate MVCC visibility and write skew

This is optional. Run a small Python script in your terminal to inspect MVCC version selection and write-skew detection.

```sh
python3 - <<'EOF'
versions = [(1, "on_call"), (3, "off_call"), (5, "uncommitted")]
committed = {1, 3}

def mvcc_read(snap):
    vis = [(tx, v) for tx, v in versions if tx <= snap and tx in committed]
    return max(vis)[1] if vis else None

print("snapshot 2 sees:", mvcc_read(2))
print("snapshot 6 sees:", mvcc_read(6))

a_r, a_w = {"doc:alice", "doc:bob"}, {"doc:alice"}
b_r, b_w = {"doc:alice", "doc:bob"}, {"doc:bob"}
is_skew = a_w.isdisjoint(b_w) and bool(a_r & b_w) and bool(b_r & a_w)
print("write skew detected:", is_skew)
EOF
```

Expect:

```text
snapshot 2 sees: on_call
snapshot 6 sees: off_call
write skew detected: True
```

- [ ] Run the script and verify snapshot 2 sees `on_call` while snapshot 6 sees `off_call` (ignoring uncommitted `tx5`).
- [ ] Add `5` to `committed` and re-run to confirm snapshot 6 now sees `uncommitted`.
- [ ] Change `b_w` to `{"doc:alice"}` and confirm `is_skew` becomes `False` (it is now a same-key lost update instead).
