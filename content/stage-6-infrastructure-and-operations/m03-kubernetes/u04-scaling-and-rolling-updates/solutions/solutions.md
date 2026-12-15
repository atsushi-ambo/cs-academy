# Solutions

## `max_pods_during_rollout`

When `max_surge` is a percentage string, strip `%` and round up with `math.ceil` before adding to `desired`. Time and space are O(1).

## `min_available_pods`

When `max_unavailable` is a percentage string, strip `%` and round down with `math.floor`, then subtract from `desired` and clamp at 0. Time and space are O(1).

## `next_rollout_action`

Check completion first, then prefer creating new pods within the `maxSurge` budget, then terminating old pods within the `maxUnavailable` budget, and otherwise wait for new pods to become ready. Time and space are O(1).
