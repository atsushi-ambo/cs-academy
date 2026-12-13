# Design a geospatial proximity service (Geohash and Quadtree)

## Why this matters

Nearby search ("coffee shops within 2 km") powers maps, ride-hailing, and delivery apps. Scanning every business row with a SQL square-root formula does an O(N) full table scan on every request. Spatial indexes collapse 2D coordinates into fast prefix lookups or balanced tree traversals.

## Proximity search pipeline

```text
Client (lat, lon, radius) --> Location Service
                                  |--> 1. Spatial Index (Geohash center + 8 neighbors, or Quadtree)
                                  |--> 2. Exact Haversine Filter (dist <= radius_km)
                                  v
                           Place Metadata Cache / Read Replica
```

## Key design decisions

- **Geohash (uniform grid + string prefix)**:
  - Interleaves longitude bits (even) and latitude bits (odd), grouping every 5 bits into a base-32 character (`0-9`, `b-z` excluding `a, i, l, o`).
  - Nearby points usually share a common prefix, enabling simple B-tree or Redis sorted-set prefix queries.
  - **Boundary problem**: Two places 50 meters apart can sit on opposite sides of a grid line with completely different prefixes. Always query the target cell **plus its 8 adjacent neighbors**.
- **Quadtree (adaptive in-memory tree)**:
  - Recursively splits a bounding box into 4 quadrants whenever a leaf exceeds `capacity` (and `depth < max_depth`).
  - Adapts naturally to skewed densities (dense Manhattan blocks vs. sparse rural highways) and fits the full index of static places in a few hundred MB of RAM across read replicas.
- **Two-stage filtering**: Use the spatial index for a fast coarse candidate list, then run **Haversine** great-circle distance on the candidates to enforce the exact `radius_km` and sort results.
- **Read-heavy optimization**: Business locations change rarely, so read replicas and edge caches absorb search QPS while updates rebuild or replicate asynchronously.

## Common mistakes

- Querying only the user's single Geohash cell without checking the 8 neighboring cells.
- Splitting a Quadtree node without a `max_depth` cap, causing infinite recursion when two places share identical coordinates.
- Running full-table trigonometric math across millions of rows instead of narrowing candidates via a spatial index first.

## Summary

Use Geohash prefixes (including all 8 neighbor cells) or a capacity-and-depth-bounded Quadtree to narrow spatial candidates in sub-millisecond time, then apply exact Haversine distance filtering and sorting.

### Model answer

A geospatial proximity service scales read-heavy nearby queries by narrowing candidates through a spatial index before computing exact Haversine distances. Geohash encodes interleaved longitude and latitude bits into base-32 strings for fast prefix lookups, but queries must include the 8 neighboring cells to avoid missing places across grid boundaries. Alternatively, an in-memory Quadtree adapts to uneven city-versus-rural density by splitting quadrants only when point counts exceed capacity up to a maximum depth.
