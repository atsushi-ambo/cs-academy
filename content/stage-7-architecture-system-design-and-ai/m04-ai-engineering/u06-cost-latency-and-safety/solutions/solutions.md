# Solutions

## `estimate_cost`

Rejecting any negative token count or rate prevents silent negative invoices. Computing the weighted
sum before dividing by `1_000_000` and rounding to 6 decimal places runs in O(1) time and space.

## `summarize_latency`

Enforcing `request_ms <= first_token_ms <= done_ms` guarantees non-negative TTFT, generation time,
and total latency. Guarding `gen_ms > 0 and output_tokens > 0` avoids `ZeroDivisionError` when a
response finishes instantaneously or emits zero tokens. Time and space are O(1).

## `sanitize_input`

Checking blocked phrases case-insensitively before running regexes short-circuits injection attempts
immediately. Ignoring empty strings in `blocked_phrases` prevents an accidental empty rule from
blocking every input. Applying the two `re.sub` passes runs in O(n) time for input length n.

## `route_request`

Checking the user's token budget before looping prevents unnecessary upstream calls when the caller
is already over quota. Catching `RuntimeError` per model lets execution fall through to the next
candidate, and deducting `budgets[user_id]` only after `call_model` returns ensures failed calls
never charge the user. For m models, routing overhead is O(m).

## Next practice

- Add exponential backoff between retries on transient `RuntimeError` failures
- Track per-model cost totals inside `route_request`
- Add a sliding-window rate limiter alongside the token budget
