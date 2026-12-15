# Solutions

## `extract_json_object`

Stripping optional Markdown fences before calling `json.loads` handles the most common LLM
formatting quirk. Explicitly requiring `isinstance(parsed, dict)` ensures callers never receive a
JSON array or scalar where an object is expected.

## `backoff_delay`

Validating `attempt >= 0`, `base_delay > 0`, and `max_delay >= base_delay` prevents negative sleeps
or broken caps. `min(max_delay, base_delay * (2 ** attempt))` runs in O(1) time.

## `route_with_fallback`

Catching only transient exceptions (`TimeoutError`, `ConnectionError`, `ValueError`) lets
`PermissionError` propagate immediately (fail fast). Recording every attempt in `attempts` makes
fallback rates and provider instability immediately observable.

## Next practice

- Add full jitter (`random.uniform(0, delay)`) to prevent thundering-herd retries
- Enforce a total deadline across all providers and retries
- Add an in-memory circuit breaker that skips a provider after 3 consecutive failures
