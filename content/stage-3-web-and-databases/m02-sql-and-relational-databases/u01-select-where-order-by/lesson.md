# SELECT, WHERE, ORDER BY

## Why

A fleet has hundreds of servers. You cannot read them all. You ask a question: "Which production servers have 8 or more cores, biggest first?" SQL is the language for that question. A table holds the data. A query asks.

## Picture

```text
servers (table)
+----+----------+---------+-----------+
| id | hostname | env     | cpu_cores |   <- columns
+----+----------+---------+-----------+
|  1 | web-01   | prod    |         4 |   <- row
|  4 | db-01    | prod    |        16 |
|  3 | web-03   | staging |         2 |
+----+----------+---------+-----------+

SELECT hostname FROM servers   keep these columns
WHERE env = 'prod'             keep rows that match
ORDER BY cpu_cores DESC        sort what is left
LIMIT 1                        keep the first row only
```

Text description: a table is a grid of rows and columns. A query picks columns, drops rows that fail the WHERE test, sorts the rest, and cuts the list to LIMIT rows.

## Example

```sql
SELECT hostname, cpu_cores
FROM servers
WHERE env = 'prod' AND retired_on IS NULL
ORDER BY cpu_cores DESC, hostname
LIMIT 5;
```

From Python, send the same text with values in a tuple:

```python
db.execute("SELECT hostname FROM servers WHERE env = ?", ("prod",)).fetchall()
```

## Common mistakes

- Writing `owner = NULL`. NULL means "unknown", so this test is never true. Use `owner IS NULL`.
- Forgetting that AND binds tighter than OR. Add parentheses.
- Expecting `<> 'ops'` to return rows where owner is NULL. It does not.
- Using LIMIT without ORDER BY. The "first" rows are then not defined.
- Thinking LIKE is case sensitive. In SQLite it ignores case for plain English letters.

## Real-world use

On-call engineers filter a server inventory, a deploy table, or a log table with the same four clauses. Dashboards run these queries all day.

## Summary

SELECT picks columns, WHERE picks rows, ORDER BY sorts, LIMIT cuts. NULL needs IS NULL. Bind values with `?`.
