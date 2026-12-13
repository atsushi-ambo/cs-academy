# Garbage collection (reference counting and mark-and-sweep)

## Why

Manual `free()` risks dangling pointers and memory leaks. Managed runtimes reclaim unreachable heap objects automatically using **reference counting**, **mark-and-sweep**, or a hybrid of both.

## Reference counting vs. Mark-and-sweep

- **Reference counting**: tracks incoming pointer counts on each object. Frees immediately at count `0` (cascading to children), but leaks **reference cycles** (`A <-> B`) and anything reachable only from those cycles.
- **Mark-and-sweep**: traverses the object graph from the **root set** (DFS/BFS) to mark all reachable objects *live*, then sweeps everything unmarked — cleanly reclaiming cycles.

## Modern runtimes

- **Tri-color marking** (white/gray/black) enables incremental and concurrent tracing.
- **Generational GC** collects short-lived young objects frequently and scans long-lived old objects rarely.

## Common mistakes

- Forgetting a `live` visited set during the mark phase, causing infinite loops on cyclic heaps.
- Deduplicating `roots` when computing reference counts (two stack variables pointing to the same object contribute `+2`, not `+1`).
- Failing to ignore dangling IDs not present in `heap`.

## Model explanation

Reference counting reclaims objects immediately as soon as their count drops to zero, avoiding long stop-the-world pauses, but it cannot collect unreachable reference cycles because cycle members keep each other's counts above zero. Mark-and-sweep traces reachability from the root set, so it naturally collects unreachable cycles, at the cost of periodic tracing passes that pause or run concurrently with the program.
