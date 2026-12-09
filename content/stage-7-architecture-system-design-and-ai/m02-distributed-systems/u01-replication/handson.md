# Hands-on · simulate replication lag and failover

This is optional. Run a small Python script in your terminal to observe replication lag, monotonic reads, and failover promotion.

```sh
python3 - <<'EOF'
log = [(1, "status", "draft"), (2, "status", "published")]
followers = [
    {"id": "f1", "offset": 1, "healthy": True, "data": {"status": "draft"}},
    {"id": "f2", "offset": 2, "healthy": True, "data": {"status": "published"}},
    {"id": "f3", "offset": 2, "healthy": False, "data": {"status": "published"}},
]

# Monotonic read with min_offset = 2
fresh = [f for f in followers if f["healthy"] and f["offset"] >= 2]
print("monotonic read from:", fresh[0]["id"], fresh[0]["data"]["status"])

# Failover promotion
healthy = [f for f in followers if f["healthy"]]
winner = min(healthy, key=lambda f: (-f["offset"], f["id"]))
print("promoted leader:", winner["id"], "at offset", winner["offset"])
EOF
```

Expect:

```text
monotonic read from: f2 published
promoted leader: f2 at offset 2
```

- [ ] Run the script and confirm `f2` is chosen for both the monotonic read and failover promotion.
- [ ] Mark `f2` unhealthy in the script and re-run to verify `f1` is promoted instead.
- [ ] Note how many log entries would be lost if `f1` is promoted while the old leader was at offset 2.
