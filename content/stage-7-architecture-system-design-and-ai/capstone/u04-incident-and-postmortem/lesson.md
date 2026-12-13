# Incident and postmortem

## Why this matters

Every production system eventually breaks. Senior engineers are judged not by zero incidents, but by how calmly they mitigate user impact, quantify blast radius, and turn outages into permanent guardrails.

## Incident response loop

1. **Detect**: Page on SLO burn rate (for example, >= 14.4x over 1 hour), not noisy CPU spikes.
2. **Assess**: Measure blast radius (5xx rate, affected tenants, top failing endpoint).
3. **Mitigate first**: Roll back a recent deploy or enable fallback before deep debugging.
4. **Verify**: Confirm error rate and p95 latency return inside SLO.
5. **Learn**: Write a blameless postmortem with sorted timestamps and owned P0/P1 action items.

## Blameless framing

- **Weak**: "Engineer deployed a bad prompt and forgot to test."
- **Strong**: "CI had no offline eval gate for malformed LLM JSON, allowing a prompt change that increased 500s on `/tickets`."

## Summary

Mitigate first, measure TTD/TTM/MTTR accurately, and encode every lesson as an automated test, alert, or CI gate.

### Model answer

A blameless postmortem treats an incident as a system failure rather than an individual mistake, which encourages engineers to share exact timelines without fear. Telling people to "be more careful" does not prevent recurrence under pressure. Instead, our P0 action item owned by the backend on-call engineer is to add a CI integration test that enforces a 2-second LLM timeout and deterministic fallback, verified by a failing test when the timeout is removed.
