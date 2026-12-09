# Monolith, modular monolith, microservices

## Why this matters

Splitting a system into microservices too early adds network latency, cascading failures, and deployment overhead. Keeping a monolith without module boundaries creates a tangled ball of mud. Understanding boundaries, dependency cycles, fan-out latency, and incremental migration lets you evolve an architecture safely.

## Strangler fig routing

```text
                +--> /orders/*  --> [ orders-service ]
client -> router|
                +--> /*         --> [ legacy monolith ]
```

A router sits in front of the monolith and forwards migrated prefixes to new services while keeping everything else on the monolith.

## Example

```python
routes = {"/orders": "orders-svc", "/orders/export": "export-svc"}
path = "/orders/export/csv"
matches = [
    (len(prefix), svc)
    for prefix, svc in routes.items()
    if path == prefix or path.startswith(prefix.rstrip("/") + "/")
]
print(max(matches)[1] if matches else "monolith")
```

This prints `export-svc` because `/orders/export` is the longest matching prefix.

## Common mistakes

- Allowing cross-module calls to private helpers (`_internal`) in a modular monolith.
- Ignoring circular dependencies until you try to extract a service.
- Using substring matching (`prefix in path`) in a strangler router instead of path-boundary prefix matching.

## At work

Teams enforce module boundary checks in CI, measure downstream fan-out before splitting services, and use strangler-fig routing to migrate traffic gradually with fast rollbacks.

## Summary

Enforce clean, acyclic module boundaries first; account for fan-out latency and cascading failures before splitting; and migrate incrementally with the strangler fig pattern.

### Model answer

Starting with a modular monolith avoids network fan-out latency, cascading failures, and distributed operations while still enforcing clear module boundaries and acyclic dependencies. When a specific module needs independent scaling or deployment, the strangler fig pattern puts a router in front and shifts one URL prefix at a time to a new microservice while leaving unmigrated traffic on the monolith.
