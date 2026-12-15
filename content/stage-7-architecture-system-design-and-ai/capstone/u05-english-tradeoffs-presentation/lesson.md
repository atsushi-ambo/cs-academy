# Five-minute English presentation of the trade-offs

## Why this matters

Building a reliable system is only half of senior engineering; the other half is explaining **why** you made each architectural choice clearly in English under strict time constraints.

## The 300-second pitch blueprint

| Section | Target Time | Focus |
| --- | --- | --- |
| 1. Context & SLO | 40 s | User pain, v1 scope, non-goals, 99.9% SLO |
| 2. Architecture | 65 s | API + SQLite + LLM fallback + Kubernetes/CI |
| 3. Key Trade-offs | 95 s | Decision, alternative, benefit, cost, mitigation |
| 4. Incident & Evidence | 60 s | Eval accuracy, p95 latency, MTTR, P0 guardrail |
| 5. Next Steps | 30 s | Revisit triggers and v2 roadmap |

## Slide and delivery rules

- Aim for **5 slides** (4–7 max), at most **4 bullets per slide**, and **<= 14 words per bullet**.
- Keep spoken scripts around **600–650 words** (120–130 WPM) so you finish in 240–300 seconds with a clean Q&A buffer.
- Answer every Q&A question with **Direct Answer -> Evidence -> Boundary/Next Step**.

## Summary

Lead with why, quantify your results, own your trade-offs honestly, and finish on time.

### Model answer

Our support team tags 10,000 tickets daily by hand, so we built a Support Ticket Triage Service using a Python HTTP API, SQLite, and an LLM classifier deployed on Kubernetes with CI gates. We chose SQLite over managed Postgres for v1 to eliminate database operations and ship in one week, accepting lower concurrent write throughput as the trade-off. To mitigate that risk, we keep transactions short behind a repository interface and set a revisit trigger at 50 writes per second. On our offline eval set, triage accuracy reached 92% with a 420 ms p95 latency, and our simulated incident drill reduced rollback MTTR to 18 minutes by adding a CI JSON-fallback test.
