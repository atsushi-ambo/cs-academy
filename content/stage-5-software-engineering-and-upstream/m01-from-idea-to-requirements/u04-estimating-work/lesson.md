# Estimating work

## Why
Unrealistic deadlines happen when teams treat optimistic guesses as commitments. Breaking work down, quantifying uncertainty with PERT, and planning against real velocity make delivery predictable.

## Diagram
```text
big feature -> work breakdown -> PERT (O, M, P) per task -> sprint capacity + buffer
```

## Example
```python
o, m, p = 2, 5, 14
expected = (o + 4 * m + p) / 6
sd = (p - o) / 6
print(f"Expected: {expected:.2f}d, SD: {sd:.2f}d")
```

## Common mistakes
- Committing to the optimistic or most-likely number without accounting for pessimistic tail risk.
- Planning 100% of sprint hours with no buffer for reviews, bugs, or support.
- Estimating huge, unsplit epics instead of breaking them into 1–3 day tasks.

## Real-world use
Engineering teams combine work breakdown, three-point estimates, and rolling sprint velocity to give product stakeholders realistic delivery windows instead of brittle single dates.

## Summary
Split large tasks, quantify uncertainty with `(O + 4M + P) / 6` and `(P - O) / 6`, and plan capacity from historical velocity with a buffer.
