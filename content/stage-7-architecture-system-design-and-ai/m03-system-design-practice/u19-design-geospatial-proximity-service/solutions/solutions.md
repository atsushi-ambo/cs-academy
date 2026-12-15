# Solutions

## `encode_geohash`

Validate `lat` (`[-90, 90]`), `lon` (`[-180, 180]`), and `precision` (`1..12`), then bisect longitude on even bit positions and latitude on odd bit positions. Pack every 5 bits MSB-first into the base-32 Geohash alphabet. Runs in O(precision) time.

## `haversine_km`

Convert coordinates to radians and apply the Haversine spherical law with Earth radius `6371.0` km, clamping the radical argument with `min(1.0, ...)` against minor float rounding. Runs in O(1) time.

## `find_nearby_places`

Encode each place at sufficient precision to test `allowed_prefixes` first (spatial coarse filter), then compute `haversine_km` only on prefix matches and retain those within `radius_km`, sorted by `(distance_km, id)`. Runs in O(N) time plus O(M log M) sorting over `M` matches.

## Next practice

- Implement a 3x3 Geohash neighbor prefix lookup so callers never pass `allowed_prefixes` manually
- Build an in-memory Quadtree with `split` at `capacity` and `max_depth` bounds
