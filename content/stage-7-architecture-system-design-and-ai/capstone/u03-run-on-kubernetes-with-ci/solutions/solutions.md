# Solutions

## `audit_container_spec`

Checking each policy independently and sorting the returned violation codes makes CI failures actionable and deterministic.
This runs in O(1) time and O(1) space for a fixed number of checks.

## `evaluate_rollout`

Evaluating `unavailable > max_unavailable` first ensures an unhealthy rollout is flagged as `"degraded"` immediately rather than masked as `"progressing"`.
This runs in O(1) time and O(1) space.

## `plan_ci_stages`

Collecting required stages in a set and filtering a canonical pipeline order list guarantees duplicate-free, correctly ordered CI stages.
For f changed files, this runs in O(f) time and O(1) extra space.
