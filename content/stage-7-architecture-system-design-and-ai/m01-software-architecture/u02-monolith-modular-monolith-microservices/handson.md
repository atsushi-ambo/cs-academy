# Hands-on · compare fan-out latency and route prefixes

This is optional. Use any terminal with Python 3 installed.

## 1. Compare in-process, parallel, and sequential fan-out

```sh
python3 -c '
calls_ms = [15, 22, 48, 19]
overhead_ms = 4
print("in-process (~0.1ms each):", round(0.1 * len(calls_ms), 2), "ms")
print("parallel RPC:", max(calls_ms) + overhead_ms, "ms")
print("sequential RPC:", sum(t + overhead_ms for t in calls_ms), "ms")
'
```

Expect `0.4 ms` in-process, `52 ms` parallel, and `120 ms` sequential.

## 2. Test strangler-fig route matching

```sh
python3 -c '
routes = {"/orders": "orders-svc", "/orders/export": "export-svc"}
for path in ("/orders", "/orders/42", "/orders/export/2026", "/orders-old", "/users/1"):
    matches = [(len(p), s) for p, s in routes.items() if path == p or path.startswith(p + "/")]
    target = max(matches)[1] if matches else "monolith"
    print(f"{path:20} -> {target}")
'
```

Verify that `/orders-old` routes to `monolith` while `/orders/export/2026` routes to `export-svc`.

- [ ] Run the fan-out comparison and compare in-process vs network latency.
- [ ] Run the strangler router check and verify boundary behavior on `/orders-old`.
