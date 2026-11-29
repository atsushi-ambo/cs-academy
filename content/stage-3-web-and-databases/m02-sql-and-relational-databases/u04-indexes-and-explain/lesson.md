# Indexes and EXPLAIN

## Why

A query that was fast with 1,000 rows can crawl with 10 million. The cause is often a full table scan: the database reads every row to find a few. An index lets it jump to the rows. EXPLAIN shows which one it chose.

## Picture

```text
Without an index                     With an index on server_id
SCAN deployments                     SEARCH deployments USING INDEX idx (server_id=?)

row 1  row 2  row 3 ... row n        index (sorted)        table
read every row: O(n)                 ... 6 -> row 912      jump straight to the rows
                                     ... 7 -> row 15, row 80    in O(log n)
                                     ... 8 -> row 301
```

Text description: a scan checks all n rows one by one. An index is a sorted list of values with a pointer to each row. SQLite searches the sorted list in O(log n) steps and follows the pointers.

## Example

```sql
EXPLAIN QUERY PLAN
SELECT id FROM deployments WHERE server_id = 7;
-- SCAN deployments

CREATE INDEX idx_deployments_server ON deployments (server_id);
-- SEARCH deployments USING COVERING INDEX idx_deployments_server (server_id=?)
```

A composite index `(env, deployed_at)` works for `env = ?` and for `env = ? AND deployed_at >= ?`. The lesson example scans for `deployed_at` alone. With suitable data and statistics, SQLite may use a skip-scan across the env values.

## Common mistakes

- Wrong column order in a composite index. Put equality columns first and the range or sort column last.
- Wrapping the column in a function or calculation, such as `date(col) = ?` or `col + 0 = ?`. These expressions cannot seek on a plain index on col. A matching expression index can help.
- Indexing every column. Each index slows INSERT, UPDATE, and DELETE and uses disk space.
- Guessing instead of measuring. Run EXPLAIN QUERY PLAN before and after.
- Expecting an index to help on a tiny table, or when a query needs most of the rows.

## Real-world use

A slow dashboard or API usually means one missing index. Teams read the plan, add the smallest index that fixes it, and check that nothing else got slower.

## Summary

In these plans, SCAN walks the table or index. SEARCH seeks to a subset. Plan labels can change between SQLite releases. Composite indexes work from the left. Keep columns bare in WHERE. Every index costs time on every write, so add only the ones you need.
