# Solutions

## `tumble_window_sum`

Computing `bucket = (event_time // window_size) * window_size` maps every event deterministically to its event-time tumbling window regardless of arrival order.
For `n` events and `w` active windows, time is O(n) and space is O(w).

## `rebuild_account_state`

Folding the event list from `(balance=0, applied=0)` enforces domain invariants (`balance >= amount` on withdrawals) deterministically on every replay.
For `n` events, time is O(n) and extra space is O(1).

## `apply_idempotent_payments`

Copying `balances` and `processed_ids` preserves immutability, while skipping any `event_id` already in `new_processed` prevents duplicate redeliveries from double-charging accounts.
For `a` accounts, `p` processed IDs, and `e` incoming events, time is O(a + p + e) and space is O(a + p + e).

## Next practice

- Add sliding/hopping windows where one event contributes to multiple overlapping windows
- Add periodic snapshots to `rebuild_account_state` so replays start from the latest snapshot instead of offset 0
- Expire old idempotency keys using a TTL window while keeping bounded memory
