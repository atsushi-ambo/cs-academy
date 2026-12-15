# Hands-on · simulate circuit breakers, bulkheads, and jittered retries

This is optional. Use any terminal with Python 3 installed.

## 1. Trace circuit breaker transitions over timestamps

```sh
python3 -c '
state, fails, opened_at = "closed", 0, 0
for ts, ok in [(0, False), (1, False), (2, True), (7, True)]:
    if state == "open" and ts - opened_at >= 5:
        state = "half_open"
    if state == "open":
        print(ts, "rejected", state); continue
    if ok:
        fails = 0; state = "closed"; print(ts, "ok", state)
    else:
        fails += 1
        if state == "half_open" or fails >= 2:
            state = "open"; opened_at = ts
        print(ts, "fail", state)
'
```

Verify that timestamp `2` is rejected while `open`, and timestamp `7` probes in `half_open` and closes the circuit.

## 2. Compare synchronized backoff against seeded full jitter

```sh
python3 -c '
import random
rng = random.Random(7)
for attempt in range(4):
    upper = min(10, 1 * (2 ** attempt))
    jittered = round(rng.uniform(0, upper), 3)
    print(f"attempt={attempt} upper={upper}s jittered={jittered}s")
'
```

Confirm that every jittered delay stays between `0` and `upper`.

- [ ] Run the circuit breaker trace and verify the `rejected` and recovery lines.
- [ ] Run the full-jitter script and confirm delays stay within `[0, upper]`.
