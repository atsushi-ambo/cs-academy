# Solutions

## `evaluate_circuit_breaker`

Tracking `state`, `consecutive_failures`, and `opened_at` lets the circuit transition from `open` to `half_open` once `timestamp - opened_at >= cooldown_seconds`. A passing probe resets to `closed`, while a failing probe re-opens immediately. For `n` events, time is O(n) and extra space is O(1).

## `bulkhead_dispatch`

Maintaining a separate counter per dependency inside `active` isolates slow downstreams so one saturated pool never consumes slots belonging to another. For `r` requests and `s` services, time is O(r + s) and extra space is O(s).

## `jittered_retry_schedule`

Computing `min(max_delay, base_delay * (2 ** attempt))` bounds the exponential growth first, and multiplying by `rand_units[attempt]` in `[0, 1]` yields full jitter that spreads retry waves apart. For `k` attempts, time and extra space are O(k).

## Next practice

- Allow multiple consecutive successful probes in `half_open` before closing
- Combine `bulkhead_dispatch` with a queue timeout per partition
- Track a sliding-window retry budget across all requests
