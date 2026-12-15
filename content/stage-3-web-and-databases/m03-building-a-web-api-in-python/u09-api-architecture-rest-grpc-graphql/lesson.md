# API architecture: REST, gRPC, GraphQL, gateways, and pagination

## Why this matters

Choosing the wrong API style or pagination scheme creates real production pain: chatty mobile screens over-fetching REST payloads, offset pagination skipping rows when new records arrive, or unrestricted GraphQL queries taking down backend databases. Understanding REST, gRPC, GraphQL, gateway controls, and cursor pagination lets you design fast, safe API boundaries.

## Gateway routing and style comparison

```text
client ---> [ API Gateway: longest-prefix route + rate limit ]
                 |                |                 |
                 v                v                 v
            REST (JSON)     GraphQL (BFF)      gRPC (internal)
```

- **REST**: resource URLs, HTTP verbs, and cache-friendly responses for public APIs.
- **gRPC**: compact binary payloads over HTTP/2 with strict schemas for low-latency service-to-service calls.
- **GraphQL**: client-specified field trees that avoid over-fetching, guarded by query depth limits.

## Example

```python
items = [{"id": 1}, {"id": 2}, {"id": 3}, {"id": 4}]
after_id = 2
limit = 2
page = [row for row in items if row["id"] > after_id][:limit]
print(page)
```

Cursor (`after_id > 2`) returns IDs `3` and `4` reliably even if item `0` is inserted at the front.

## Common mistakes

- Using `OFFSET` pagination on fast-changing feeds, causing duplicate or skipped rows across pages.
- Matching API gateway prefixes in insertion order instead of longest-prefix match, sending `/api/v2/orders` to `/api`.
- Exposing GraphQL without a maximum query depth, allowing deeply nested cyclic queries to overload the server.

## At work

Teams often expose REST or GraphQL at an API gateway (which enforces auth and sliding-window rate limits) while backend microservices talk over gRPC internally, and list endpoints use cursor pagination (`after_id` + `limit`).

## Summary

Pick REST for public cacheable resources, gRPC for internal low-latency RPC, and depth-limited GraphQL for flexible aggregation, backed by gateway rate limits and keyset pagination.

### Model answer

Use REST for public cacheable HTTP APIs, gRPC for typed low-latency service-to-service calls, and GraphQL (with depth limits) when clients need tailored nested fields without over-fetching. Cursor pagination filters directly past the last seen ID instead of counting rows from the start, preventing duplicate or skipped items when records are inserted or deleted concurrently.
