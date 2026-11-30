# GitHub: push, pull, and pull requests

## Why
Your teammate's new commits first reach the shared repository. Your local checkout can stay behind.

## Map
```text
             before fetch   after fetch
local main        A              A
origin/main       A              B   (local tracking name)
server main       B              B   (parent A)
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
