# Finding the real problem

## Why
A team can deliver the requested app and still leave readers unable to renew after closing.

## Diagram
```text
support notes -> count failed tasks -> state the problem -> test a change
```
Read from left to right. Each box gives the next box something it can use.

## Example
```python
outcomes = [True, False, True]
print(sum(outcomes) >= 2)
```
The model prints `True`. Two of three attempts succeeded, so this trial meets its count target.

## Common mistakes
Repeated reports can describe one failure. Treating each report as a new failure makes the count too high.
A trial with one success in one attempt can still fall below the minimum sample size.

## Real-world use
Use support notes to learn where a task fails. Ask readers about those cases before you design a change.

## Summary
Name the user and task. Record the failure, then set a measurable goal for a small trial.
