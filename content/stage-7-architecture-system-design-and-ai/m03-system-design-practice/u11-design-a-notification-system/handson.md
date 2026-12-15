# Hands-on · trace retry backoff and DLQ routing

This is optional. Run Python 3 in your terminal to simulate a worker retrying a transient failure up to 4 attempts before moving it to the DLQ.

```sh
python3 -c '
max_attempts = 4
for attempt in range(max_attempts + 1):
    if attempt < max_attempts:
        delay = min(30, 2 * (2 ** attempt))
        print(f"attempt={attempt} action=retry wait={delay}s")
    else:
        print(f"attempt={attempt} action=dlq")
'
```

Expect delays `2s`, `4s`, `8s`, `16s`, followed by `action=dlq` on attempt 4.

- [ ] Run the snippet and verify the progression.
- [ ] Raise `max_attempts` to `6` and confirm the cap of `30s` holds on later retries.
