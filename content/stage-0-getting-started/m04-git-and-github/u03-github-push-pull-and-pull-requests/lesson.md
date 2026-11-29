# GitHub: push, pull, and pull requests

## Why
Your teammate's new commits first reach the shared repository. Your local checkout can stay behind.

## Map
```text
local main       A
local origin/main A -- after fetch points to B
server main      B (parent A)
```
Fetch refreshes the local tracking name to B. Pull can then move local main to B.

## Example
```python
local, remote = "A", "B"
tracking = remote
print(local, tracking)
```
This prints `A B`. The assignment to tracking models fetch.

## Common mistake
Seeing B at origin/main does not mean your working files come from B. Check the branch you have switched to.
Push updates a remote branch. Opening and merging a PR are separate actions.

## At work
Push an alert fix to its own branch. Open a PR with the team's branch as base and your fix branch as head.

## Summary
Fetch updates your view of the remote. Pull can integrate its work. Push asks the remote to update a branch.

## Model answer

Fetch updates my local origin/main and downloads missing commits. My own main stays where it was. Pull with --ff-only fetches and then moves my main if it can fast-forward.
