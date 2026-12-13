# Enterprise AI deployment: RBAC, audit logs, and SLOs

## Why this matters

Shipping an AI prototype to a single team is easy; deploying it across an enterprise with strict
security, compliance, and uptime requirements is the core job of a Forward Deployed Engineer. Every
request must pass tenant-isolated **RBAC**, leave a tamper-evident **audit log**, and stay within
agreed **SLO** error budgets.

## Enterprise control plane

```text
request -> tenant isolation -> RBAC check -> AI pipeline -> hash-chained audit log
                                                  |
                                         latency & error metrics -> SLO / error budget gate
```

- **Tenant isolation** runs first: no role—not even `admin`—crosses tenant boundaries.
- **Hash-chained audit logs** link every event with `sha256(prev_hash + canonical_json(entry))`.
- **SLO gates** track availability, p95 latency, and remaining error budget to decide when to ship
  or freeze changes.

## Example

```python
import hashlib, json

def chain_hash(prev_hash, entry):
    payload = json.dumps(entry, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev_hash + payload).encode("utf-8")).hexdigest()

h1 = chain_hash("GENESIS", {"actor": "alice", "action": "read", "allowed": True})
h2 = chain_hash(h1, {"actor": "bob", "action": "delete", "allowed": False})
print(len(h1), h1 != h2)
```

Each entry commits cryptographically to both its own fields and every preceding entry.

## Common mistakes

- Letting an org `admin` role short-circuit tenant checks, creating a cross-tenant data breach.
- Hashing `json.dumps(entry)` without `sort_keys=True`, causing non-deterministic hashes across
  key orderings.
- Measuring only mean latency while p95 latency spikes above the customer's timeout SLA.

## At work

Export RBAC denials, audit-chain verification status, and SLO error budget burn rate to your
production dashboard on day one. When error budget hits zero, freeze prompt and model upgrades
until reliability is restored.

## Summary

Enforce tenant isolation before role checks, record canonical SHA-256 hash-chained audit logs, and
gate AI rollouts on availability and p95 latency SLOs.

### Model answer

Enforcing tenant isolation before role checks guarantees that even an org admin can never read
another customer's documents or tools. Hash-chaining audit logs lets security teams verify that no
access record was altered or deleted after an incident. Finally, tying releases to SLO error
budgets provides an objective rule to freeze risky model or prompt rollouts when availability or
p95 latency degrades.
