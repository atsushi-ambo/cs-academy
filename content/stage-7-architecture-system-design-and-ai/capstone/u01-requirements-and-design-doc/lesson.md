# Requirements and design doc in English

## Why this matters

Before writing application code, a senior engineer writes a short English design doc so reviewers can challenge assumptions, scope, and reliability targets while edits cost minutes instead of weeks.

## Core sections of a concise design doc

1. **Title & Context**: What problem exists today and why now?
2. **Goals & Non-Goals**: What v1 delivers, and what is explicitly out of scope.
3. **SLOs & Budgets**: Target availability, p95 latency budget, and monthly error budget.
4. **Architecture & Data Flow**: Key components (API, database, LLM boundary) and failure modes.
5. **Alternatives & Trade-offs (ADR)**: At least two realistic options, why one won, and when to revisit.

## Back-of-the-envelope checks

- **Monthly error budget**: `window_days * 1440 * (100 - availability_pct) / 100`.
  At 99.9% over 30 days, you have **43.2 minutes** of allowed downtime.
- **Peak QPS**: `daily_requests / 86400 * peak_multiplier`.
- **Monthly LLM cost**: `daily_requests * avg_tokens * 30 / 1_000_000 * cost_per_million_tokens`.

## Common mistakes

- Skipping **non-goals**, which invites scope creep during implementation.
- Listing only pros for the chosen architecture and hiding operational costs.
- Setting a 99.99% SLO without budgeting for the multi-region infrastructure it requires.

## Summary

Write the contract in plain English first: bound the scope, quantify the SLO and cost, and record the trade-off you chose.

### Model answer

For v1, multi-region active-active failover is a non-goal because our internal support team operates in a single region and can tolerate a 99.9% monthly SLO. We chose SQLite over managed Postgres to minimize operational complexity and ship the vertical slice in one week. The trade-off is lower concurrent write throughput, which we mitigate by keeping write transactions short and isolating database access behind a repository layer so we can migrate to Postgres if traffic exceeds 50 writes per second.
