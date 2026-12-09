# Cost, latency, and safety

## Why this matters

Shipping an LLM feature to real users means controlling spend, keeping responses snappy, blocking
abuse, and surviving model provider outages without losing user trust.

## Request gateway flow

```text
user text -> guardrails (injection + PII) -> budget check -> primary model -> reply + charge
                                                                 |
                                                            RuntimeError
                                                                 v
                                                           fallback model
```

Guardrails run before any model call. Budget checks stop overspend early, and fallback routing
keeps the service available while only charging the budget once a reply succeeds.

## Example

```python
import re

text = "Contact dev@example.com or 555-123-4567."
clean = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[EMAIL]", text)
clean = re.sub(r"\b\d{3}-\d{3}-\d{4}\b", "[PHONE]", clean)
print(clean)
```

This prints `Contact [EMAIL] or [PHONE].`. Redacting PII before logging or forwarding reduces
accidental exposure of sensitive user details.

## Common mistakes

- Pricing input and output tokens at the same rate, which underestimates cost on verbose replies.
- Reporting only total latency when streaming UIs are bottlenecked on TTFT.
- Deducting a user's token budget before the upstream model call succeeds.

## At work

Log estimated cost, TTFT, total latency, and which model served each request as structured metrics.
Pair per-user budgets with alerts so a sudden retry storm cannot run up a surprise bill.

## Summary

Track input/output cost separately, monitor TTFT alongside total latency, sanitize inputs with
guardrails, and route through fallback models while charging budgets only on success.

### Model answer

TTFT measures how long a user waits before the first streamed token appears, whereas total latency
measures the full time until the entire response finishes. Deducting a user's token budget only
after a model succeeds ensures outages or failed fallback attempts never drain their allowance for
a request that returned no answer.
