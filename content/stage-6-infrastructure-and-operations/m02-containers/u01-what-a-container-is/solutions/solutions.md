# Solutions

## `resolve_overlay`

Scanning `reversed(layers)` mirrors OverlayFS top-down resolution. Checking `path in layer` ensures a `None` whiteout stops the lookup instead of falling through to a lower read-only layer. Time is O(L) for L layers.

## `check_cgroup_memory`

Check `limit_mb <= 0` first, then `usage_mb > limit_mb`, then the 90% warning threshold. Time and space are O(1).

## `container_isolation_summary`

Converting namespaces to a set makes membership checks O(1) each, and `any(...)` checks whether at least one mount is a persistent volume.
