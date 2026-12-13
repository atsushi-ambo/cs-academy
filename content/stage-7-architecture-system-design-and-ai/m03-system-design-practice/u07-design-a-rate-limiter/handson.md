# Hands-on · simulate bursty traffic against a token bucket

This is optional. Run Python 3 in your terminal to trace a token bucket with capacity 3 and refill rate 1 token/sec.

```sh
python3 -c '
state = {"tokens": 3.0, "last_refill": 0.0}
for t in [0.0, 0.1, 0.2, 0.3, 1.3, 2.3]:
    elapsed = max(0.0, t - state["last_refill"])
    tokens = min(3.0, state["tokens"] + elapsed * 1.0)
    state["last_refill"] = t
    ok = tokens >= 1.0
    state["tokens"] = tokens - 1.0 if ok else tokens
    print(f"t={t:.1f}s allowed={ok} remaining={state[\"tokens\"]:.2f}")
'
```

Expect the first 3 rapid requests (`0.0s`, `0.1s`, `0.2s`) to be allowed, `0.3s` to be denied, and `1.3s` / `2.3s` to be allowed after refilling.

- [ ] Run the snippet and observe how the burst exhausts the bucket then recovers.
- [ ] Double the refill rate to `2.0` and re-run to see faster recovery.
