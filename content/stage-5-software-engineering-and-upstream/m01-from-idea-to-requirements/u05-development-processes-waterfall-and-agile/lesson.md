# Development processes: waterfall and agile

## Why
A help desk wants fewer repeat calls. The team needs a way to make decisions while it builds a change.

## Diagram
```text
phase model:  define -> design -> build -> test -> release -> support
cycle model:  pick -> build and test -> show -> learn -> pick again
```
The first line shows ordered phases. The second line returns what the team learned to the next plan.

## Example
```python
points_left = 4
first_task_cost = 3
print(points_left - first_task_cost)
```
The model prints `1`. A task costing two points would need more room in this plan.

## Common mistakes
A short cycle without user feedback may repeat the same wrong idea.
A finished build does not prove that the release passed its checks.

## Real-world use
Demo the call groups early. At release, check that the groups still link to the right notes.

## Summary
Use a phase gate to control a handoff. Use short cycles to learn and update the plan.
