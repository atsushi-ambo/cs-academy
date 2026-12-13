# Hands-on · simulate LSM-tree flushes and compaction

This is optional. Run a small Python script in your terminal to observe memtable flushes, tombstone lookups, and SSTable compaction.

```sh
python3 - <<'EOF'
memtable = {"user:2": None, "user:3": "v2"}
sstable_l0 = [("user:1", "v2"), ("user:2", "v1")]
sstable_l1 = [("user:1", "v1"), ("user:2", "v0"), ("user:3", "v1")]

def lookup(key):
    if key in memtable:
        return memtable[key]
    for table in (dict(sstable_l0), dict(sstable_l1)):
        if key in table:
            return table[key]
    return None

for k in ("user:1", "user:2", "user:3"):
    print(k, "->", lookup(k))

merged = dict(sstable_l1)
merged.update(sstable_l0)
merged.update(memtable)
compacted = [(k, v) for k, v in sorted(merged.items()) if v is not None]
print("compacted:", compacted)
EOF
```

Expect:

```text
user:1 -> v2
user:2 -> None
user:3 -> v2
compacted: [('user:1', 'v2'), ('user:3', 'v2')]
```

- [ ] Run the script and confirm `user:2` resolves to `None` even though older SSTables still contain `v1` and `v0`.
- [ ] Confirm `user:2` disappears from `compacted` once all levels are merged together.
- [ ] Explain why dropping the tombstone would be unsafe if `sstable_l1` had not been included in the compaction.
