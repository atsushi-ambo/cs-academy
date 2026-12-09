# Solutions

## `find_boundary_violations`

Each edge is split into `(module, symbol)`. Same-module calls are skipped, while cross-module calls are flagged if the target symbol starts with `_` or the target module is not in `allowed_deps.get(caller_mod, ())`.
For `e` edges and average allowed-list size `d`, time is O(e * d) (or O(e) if allowed deps are sets) and extra space is O(e).

## `fanout_latency_ms`

After validating `mode` and handling an empty list, sequential fan-out sums each call plus overhead, while parallel fan-out takes the maximum call time plus a single overhead.
For `n` services, time is O(n) and extra space is O(1).

## `strangler_route`

Each prefix is checked for an exact match or a `/` boundary match, keeping the service associated with the longest matching prefix.
For `r` routes, time is O(r * k) where `k` is the maximum prefix length, and extra space is O(1).

## `detect_cycles`

Three-state DFS tracks `visiting` (current recursion path) and `visited` (fully explored nodes) across every node in `graph`. Re-entering a `visiting` node proves a cycle, while re-entering a `visited` node in a diamond DAG does not.
For `V` modules and `E` edges, time is O(V + E) and extra space is O(V).

## Next practice

- Add a list of allowed shared kernel modules to the boundary validator
- Model fan-out with a timeout cap on slow downstream services
- Support percentage-based canary routing inside the strangler router
