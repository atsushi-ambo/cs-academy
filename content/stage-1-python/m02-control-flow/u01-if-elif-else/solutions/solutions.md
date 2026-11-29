# if, elif, else solutions

## `disk_state`

The guards handle absent and invalid readings. Checking the highest threshold first gives each valid reading one label. Time and extra space are O(1).

## `status_group`

Each failed upper bound narrows the next range. The final case covers 500 through 599. Time and extra space are O(1).

## `retry_action`

The first return enforces the retry limit. The special cases come next, so 503 gets a wait. The remaining server errors take the retry branch. Time and extra space are O(1).

## Next practice

LeetCode Explore: Math.
