# Structured outputs, retries, and model fallback routing

## Why this matters

LLM APIs experience occasional 429 rate limits, 503 outages, and malformed JSON outputs. A
production AI feature cannot crash a customer workflow on the first transient hiccup—it needs
strict JSON parsing, smart retry classification, capped backoff, and automatic model fallback.

## Resilient LLM request flow

```text
prompt -> [primary provider] --(ok + valid JSON)--> return response + attempt trace
               |
        retryable error (up to max_retries with capped backoff)
               |
               v
       [fallback provider] --(ok)--> return response + attempt trace
               |
        all exhausted -> raise RuntimeError (or fail fast on 401/403)
```

- **Strict parsing** strips Markdown code fences and verifies the payload is a JSON object (`dict`).
- **Retry classification** retries transient errors (`408`, `429`, `5xx`, timeouts, bad JSON) and
  fails fast on `400`, `401`, `403`.
- **Attempt traces** record every try so dashboards alert when fallback traffic spikes.

## Example

```python
def backoff_delay(attempt, base_delay=0.5, max_delay=4.0):
    return min(max_delay, base_delay * (2 ** attempt))

print([backoff_delay(i) for i in range(5)])
```

This prints `[0.5, 1.0, 2.0, 4.0, 4.0]`, spacing out retries without unbounded waits.

## Common mistakes

- Retrying `400` or `401` errors in a loop, burning latency budget on permanent bugs.
- Accepting any valid JSON (like a bare string or list) instead of checking `isinstance(obj, dict)`.
- Swallowing provider failure traces so nobody notices that 100% of traffic silently fell back to a
  more expensive or weaker model.

## At work

Always set an end-to-end request deadline across all retries and fallbacks. Track `fallback_rate`
as a first-class production metric alongside latency and error rate.

## Summary

Parse structured outputs strictly, retry only transient errors with capped exponential backoff,
fail fast on permission errors, and log full attempt traces across fallback providers.

### Model answer

Timeouts, rate limits, and occasional malformed JSON are transient faults that often succeed after
a short capped backoff or when routed to a healthy fallback model. Permission errors such as 401 or
403 are deterministic credential or policy failures that will not resolve on retry, so failing fast
avoids wasting latency and request quota.
