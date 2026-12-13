# Unreliable networks, clocks, and fencing tokens

## Why this matters

Distributed bugs almost always trace back to two false assumptions: that the network delivers messages quickly and that every server's clock agrees.
Using monotonic clocks for leases, fencing tokens for storage writes, and hybrid logical clocks for causality turns flaky distributed locks into safe systems.

## How fencing tokens stop zombie leaders

```text
Lock service --token 33--> Client 1 (GC pause!) --------------------\
Lock service --token 34--> Client 2 --write(token=34)--> Storage (max=34) -> OK
                                            stale write(token=33) -------> REJECTED
```

Client 1 never realizes its lease expired while paused, so safety cannot depend on Client 1 checking its own clock.
Instead, the storage server enforces `incoming_token > max_token` on every write.

## Example

```python
def hlc_receive(local_pt, local_l, local_c, remote_l, remote_c):
    new_l = max(local_pt, local_l, remote_l)
    if new_l == local_l == remote_l:
        new_c = max(local_c, remote_c) + 1
    elif new_l == local_l:
        new_c = local_c + 1
    elif new_l == remote_l:
        new_c = remote_c + 1
    else:
        new_c = 0
    return new_l, new_c

print(hlc_receive(100, 100, 2, 105, 4))
```

This prints `(105, 5)`: even though the local physical clock lags behind by 5 ticks, the HLC advances past the remote timestamp while staying close to physical time.

## Common mistakes

- Computing elapsed timeouts with `time.time()` instead of `time.monotonic()`.
- Trusting a distributed lock (like Redis `SET NX PX`) without passing a fencing token to the downstream database or object store.
- Using wall-clock Last-Write-Wins (LWW) across nodes and silently dropping newer writes when one node's clock runs ahead.

## At work

- Always use `time.monotonic()` for retries, circuit breakers, and lease checks.
- Put fencing tokens (such as ZooKeeper `zxid` or Raft term/index) in storage write preconditions (`WHERE version < $token`).
- Treat timeouts as *suspicions*, not proof that a remote node has stopped executing.

## Summary

Unreliable networks, process pauses, and skewed wall clocks mean nodes cannot trust local timers alone; monotonic leases with safety margins, storage-enforced fencing tokens, and Hybrid Logical Clocks provide real safety guarantees.

### Model answer

Wall clocks can jump forward or backward during NTP adjustments and differ across machines due to clock skew, making them unsafe for measuring lease durations or resolving concurrent writes with last-write-wins. Even with monotonic clocks, a leader can freeze in a GC pause right after checking its lease and later send a stale write after a new leader takes over. Issuing a monotonically increasing fencing token with each lease lets the storage server reject any write whose token is less than or equal to the highest token already applied.
