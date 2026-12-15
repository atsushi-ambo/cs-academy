# Solutions

## `disk_alerts`

Check both `used_pct` and `inode_pct` against `warn_pct` so inode exhaustion is never missed. Sorting gives deterministic output. Time is O(n log n) in the number of mounts.

## `memory_pressure`

Prefer the kernel's `available` figure when present, and otherwise fall back to `free + buffers + cached`. Check `< 0.10` before `< 0.20` so critical pressure is not masked by warning. Time and space are O(1).

## `triage_host`

Compose `disk_alerts`, `memory_pressure`, and the load-versus-cores check in a fixed order so alerts are predictable and easy to act on.
