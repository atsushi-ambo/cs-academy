# Solutions

## `send_group_message`

Increment `counters[channel_id]` atomically (modeled here with a dict counter) so every message in the channel receives a unique, strictly increasing `seq`.
Fan out the message to every group member except `sender`. For `m` members, fan-out takes O(m) time.

## `sync_inbox`

Filter messages strictly newer than `last_seen_seq` and sort them ascending by `seq` so reconnecting clients apply them in exact conversation order.
With `n` messages and `k` missed messages, filtering takes O(n) time and sorting takes O(k log k) time.

## `online_users`

Reject negative `timeout`, skip `None` timestamps, and keep users whose elapsed time satisfies `0 <= now - ts <= timeout`.
With `u` tracked users and `k` online users, checking takes O(u) time and sorting takes O(k log k) time.

## Next practice

- Add client-side `client_msg_id` deduplication for idempotent retries
- Track per-user read cursors across multiple devices
- Compare group fan-out for small teams (50 users) vs large broadcast channels (100,000 users)
