# Clean code: names and functions

## Why
A worker and its report can disagree if they each make a retry decision with a different rule.

## Diagram
```text
job facts -> retry decision -> text label -> report row
```
Each part takes the result of the part on its left. The label takes a bool.

## Example
```python
attempts = 3
cap = 3
can_retry = attempts < cap
print("retry" if can_retry else "stop")
```
This prints `stop`. The attempt count is at the cap.

## Common mistakes
A variable named time could hold seconds or minutes. Put the unit in the name.
Merge two copies of one rule. Let separate rules change on their own.

## Real-world use
In a worker fleet, one rule can drive both retry behavior and its audit report.

## Summary
Use names that carry meaning. Give decisions, labels, and output separate jobs.
