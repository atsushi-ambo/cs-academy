# Solutions

## `token_bucket_allow`

Compute elapsed time clamped at `0.0`, add `elapsed * refill_rate` capped at `capacity`, and deduct `cost` only if enough tokens are available. Runs in O(1) time and O(1) space.

## `sliding_window_log_allow`

Evict timestamps `<= now - window_sec` in place with slice assignment `timestamps[:] = ...`. Allow and append `now` only when `len(timestamps) < limit`. Runs in O(k) where `k` is the current log size.

## `rate_limit_headers`

Validate non-negative inputs, clamp negative `remaining` to `0`, and return stringified HTTP header values. Runs in O(1) time.

## Next practice

- Implement a sliding window counter that blends the previous and current window counts in O(1) memory
- Add `Retry-After` calculation when a token bucket rejects a request
