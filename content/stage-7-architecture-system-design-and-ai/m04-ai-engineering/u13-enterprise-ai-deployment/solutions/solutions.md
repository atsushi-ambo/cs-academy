# Solutions

## `authorize_request`

Checking `user.get("tenant") != resource_tenant` first enforces strict tenant isolation before any
role lookup. Returning explicit `(allowed, reason)` tuples makes denial reasons auditable without
leaking cross-tenant metadata.

## `verify_audit_chain`

Serializing `record["entry"]` with `sort_keys=True` and compact separators produces a deterministic
canonical JSON string. Recomputing each link from `"GENESIS"` forward catches both modified fields
and deleted leading or interior records in O(n) time.

## `evaluate_slo`

Sorting a fresh copy of `latencies_ms` leaves the caller's list untouched. Using nearest-rank p95
(`math.ceil(0.95 * n) - 1`) and clamping `error_budget_remaining` at `0.0` gives clear,
deterministic SLO gate signals.

## Next practice

- Add HMAC signing with a secret key on top of the SHA-256 audit hash chain
- Compute multi-window error-budget burn rates (1-hour vs 24-hour alerts)
- Add resource-level attributes (ABAC) such as document classification (`public`, `confidential`)
