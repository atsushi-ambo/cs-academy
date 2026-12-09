# Replication

## Why this matters

Databases replicate data across machines to survive hardware crashes and scale read traffic.
Understanding replication lag and failover prevents subtle bugs such as vanishing comments or lost updates.

## Leader-follower flow

```text
client write -> leader (log offset 10) --async/sync--> follower A (offset 10)
                                       \--lag--------> follower B (offset 7)
```

Every write appends an entry to the leader's replication log.
Followers replay the log in sequence order.
Because network delivery takes time, followers may temporarily hold older offsets than the leader.

## Example

```python
log = [(1, "bio", "v1"), (2, "bio", "v2")]
follower_state = {}
offset = 0
for seq, key, value in log:
    if seq > offset:
        follower_state[key] = value
        offset = seq
print(follower_state["bio"], offset)
```

This prints `v2 2`. Tracking the offset ensures each entry is applied at most once and lets routers check freshness.

## Common mistakes

- Assuming a follower immediately reflects a write that just succeeded on the leader.
- Allowing a client to bounce between a fresh follower and a lagging follower, breaking monotonic reads.
- Promoting an unhealthy follower or breaking offset ties non-deterministically during failover.

## At work

- Route a user's own profile edits to the leader for a short window to guarantee read-your-own-writes.
- Monitor replication lag metrics in production; alert before lag grows into minutes.
- Use semi-synchronous replication (at least one sync follower) when losing committed writes is unacceptable.

## Summary

Leader-follower replication scales reads and adds redundancy, but replication lag requires careful read routing (read-your-own-writes, monotonic reads), explicit durability choices (sync vs async), and deterministic failover promotion.

### Model answer

Followers apply the leader's replication log over the network, so replication lag can cause a client to read stale data from a follower. Routing recent writers to the leader guarantees read-your-own-writes. Synchronous replication improves durability by waiting for follower acknowledgements, whereas asynchronous replication lowers write latency at the risk of losing recent writes if the leader fails.
