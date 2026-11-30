# Solutions

## `route_request`

The route is chosen before testing for a static file. Prefix testing uses a fixed string. Time is O(p) on average for hashing a path of length p. Extra space is O(1).

## `upstream_path`

Without a path change, returning the original string costs O(1). With a change, time and new string space are O(p) for path length p.

## `client_status`

Only proxy traffic needs an upstream result. An upstream 404 remains a 404. The fixed table takes O(1) time and space.

## Next practice

- Routing a Status Page
- Tracing an Upstream Path
