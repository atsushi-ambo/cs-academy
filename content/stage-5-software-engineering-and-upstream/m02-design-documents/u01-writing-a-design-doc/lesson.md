# Writing a design doc

## Why
Coding before aligning on architecture leads to painful rewrites. A concise design doc surfaces hidden assumptions, scope boundaries, and trade-offs while changes are still cheap.

## Diagram
```text
Context -> Goals & Non-Goals -> Proposed Design -> Alternatives -> Risks & Rollout
```

## Example
```python
weights = {"simplicity": 3, "latency": 2}
options = {
    "cache": {"simplicity": 4, "latency": 5},
    "rewrite": {"simplicity": 2, "latency": 5},
}
for name, ratings in options.items():
    score = sum(weights[k] * ratings[k] for k in weights)
    print(name, score)
```

## Common mistakes
- Omitting Non-Goals, which invites scope creep during review.
- Presenting only one option with no alternatives or trade-offs.
- Skipping rollback and risk mitigation plans.

## Real-world use
Companies like Google, Stripe, and Amazon use short written design docs (or RFCs) to review technical decisions asynchronously across time zones.

## Summary
Keep design docs short and structured: state the context, guard scope with Non-Goals, compare alternatives honestly, and list mitigations for high risks.
