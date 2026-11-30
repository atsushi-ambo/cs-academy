# Answers for GitHub: push, pull, and pull requests

## `fetch_branches`

The model copies old tracking information and refreshes each advertised branch. It takes O(t + s) time and extra space for t old names and s server names.

Next practice

- Model pruning names removed on the remote

## `push_tip`

The server tip can move only when the pushed history contains it, unless the branch is new. A list membership check takes O(n) time and O(1) extra space.

Next practice

- Model an update to a named remote branch

## `pull_ff_only`

A split causes a stop. Fetch has already updated the local tracking name. The two list checks take O(n + m) time and O(1) extra space for the given histories.

Next practice

- Read ahead and behind counts from two histories
