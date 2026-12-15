# SQL query tuning and fixing real-world antipatterns

## Why this matters

Adding an index does not automatically speed up a query. Wrapping indexed columns in functions, filtering with leading wildcards, ordering composite index columns backward, running N+1 loops, or storing attributes in EAV tables all defeat the query planner and hurt data integrity.

## Sargable predicates and covering indexes

```text
Non-sargable (SCAN):   WHERE substr(created_at, 1, 7) = '2026-03'
Sargable     (SEARCH): WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'

Composite index (org_id, status, total_cents):
  SELECT total_cents WHERE org_id = ? AND status = ?
  --> SEARCH orders USING COVERING INDEX (no base-table lookup!)
```

When every column in `SELECT` and `WHERE` lives in the index and `WHERE` follows the leftmost prefix rule, SQLite answers the query directly from the index tree.

## Example

```sql
SELECT customer_id, COALESCE(SUM(total_cents), 0)
FROM orders
WHERE customer_id IN (?, ?, ?)
GROUP BY customer_id;
```

One batched query replaces `N` separate per-customer round trips.

## Common mistakes

- Writing `WHERE LOWER(email) = ?` or `WHERE amount + 10 > 100`, preventing index range scans.
- Creating `INDEX(created_at, customer_id)` when queries filter `WHERE customer_id = ? AND created_at >= ?` (equality columns belong on the left, range columns on the right).
- Storing every product attribute as `(entity_id, attr_name, attr_val)` strings in an EAV table, losing `INTEGER` types, `NOT NULL`, and `CHECK` constraints.

## At work

Backend engineers inspect `EXPLAIN QUERY PLAN` (or `EXPLAIN ANALYZE` in PostgreSQL) before shipping endpoints, replacing N+1 ORM loops with batched `GROUP BY` queries and migrating hot EAV tables into typed columns.

## Summary

Keep predicates sargable, put high-selectivity equality columns first in composite indexes, include `SELECT` columns for covering scans, batch N+1 lookups, and replace EAV with typed relational tables.

### Model answer

A predicate is non-sargable when it wraps an indexed column in a function or leading wildcard (such as substr(created_at, 1, 7) = '2026-03' or LIKE '%alex'), forcing a full table scan instead of an index search. Composite indexes follow the leftmost prefix rule so leading equality columns must appear before range columns, while replacing N+1 query loops with batched GROUP BY queries and refactoring EAV string tables into typed columns improves both performance and schema constraints.
