# Use cases and non-functional requirements

## Why
Functional features tell you what a system does on the happy path. Use-case alternate flows and non-functional requirements (NFRs) tell you how the system behaves under failure, load, and tight latency limits.

## Diagram
```text
actor -> main flow (happy path)
      \-> alternate flow (timeout / invalid input)
NFRs  -> latency (p95), availability (%), throughput (RPS)
```

## Example
```python
month_minutes = 30 * 24 * 60
error_budget = round(month_minutes * (1 - 0.999), 1)
print("99.9% error budget (min):", error_budget)
```

## Common mistakes
- Measuring only average latency instead of tail latency like p95 or p99.
- Demanding 99.999% availability without checking the cost or operational complexity.
- Skipping alternate flows in use cases until production incidents happen.

## Real-world use
Service Level Objectives (SLOs) and error budgets turn NFRs into operational numbers that guide release velocity and reliability investments.

## Summary
Document both main and alternate flows for key use cases, and specify NFRs with concrete metrics and thresholds.
