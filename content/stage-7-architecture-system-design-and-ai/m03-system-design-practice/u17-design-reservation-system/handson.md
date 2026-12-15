# Hands-on · simulate optimistic locking and TTL hold expiry

This is optional. Run Python 3 in your terminal to see how version checks reject stale concurrent updates and how expired holds restore availability.

```sh
python3 -c '
room = {"available": 2, "version": 10}
expected_a, expected_b = 10, 10
if room["version"] == expected_a and room["available"] >= 1:
    room["available"] -= 1
    room["version"] += 1
    print("Buyer A:", room)
print("Buyer B stale version ok?", room["version"] == expected_b)

holds = [
    {"id": "h1", "seats": 2, "expires_at": 100, "status": "held"},
    {"id": "h2", "seats": 1, "expires_at": 250, "status": "held"},
]
now_ts = 150
blocked = sum(h["seats"] for h in holds if h["status"] == "held" and h["expires_at"] > now_ts)
print("Currently blocked seats:", blocked)
'
```

Expect `Buyer A: {'available': 1, 'version': 11}`, `Buyer B stale version ok? False`, and `Currently blocked seats: 1`.

- [ ] Run the snippet and observe why Buyer B's stale `expected_version = 10` is safely rejected.
- [ ] Change `now_ts` from `150` to `250` and verify that `h2` expires right at its boundary, dropping `blocked` to `0`.
