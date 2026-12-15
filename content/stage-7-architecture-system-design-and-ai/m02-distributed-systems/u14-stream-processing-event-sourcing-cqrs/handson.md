# Hands-on · test event-time windowing and idempotent replay

This is optional. Run a small Python script in your terminal to observe tumbling windows and idempotent payment deduplication.

```sh
python3 - <<'EOF'
# 1. Event-time tumbling windows (window_size = 60s)
stream = [(15, 40), (72, 100), (58, 60), (125, 25)]
windows = {}
for t, amt in stream:
    w = (t // 60) * 60
    windows[w] = windows.get(w, 0) + amt
print("windows:", sorted(windows.items()))

# 2. Idempotent payment replay
balances = {"alice": 200}
seen = set()
events = [
    {"event_id": "tx-1", "account": "alice", "delta": -50},
    {"event_id": "tx-1", "account": "alice", "delta": -50},
    {"event_id": "tx-2", "account": "alice", "delta": +20},
]
for ev in events:
    if ev["event_id"] not in seen:
        balances[ev["account"]] = balances.get(ev["account"], 0) + ev["delta"]
        seen.add(ev["event_id"])
print("balances:", balances, "processed:", len(seen))
EOF
```

Expect:

```text
windows: [(0, 100), (60, 100), (120, 25)]
balances: {'alice': 170} processed: 2
```

- [ ] Run the script and verify event `(58, 60)` lands in window `0` even though it arrived after `(72, 100)`.
- [ ] Verify duplicate `tx-1` is ignored so Alice's final balance is `170` (not `120`).
- [ ] Shuffle `stream` in any order and confirm `windows` produces the exact same totals.
