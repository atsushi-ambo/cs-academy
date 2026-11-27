# Subqueries, HAVING, and SQL operators

## Why

Some questions need two steps. "Which servers have more than 3 incidents?" needs counting first, then filtering. "Which servers have no incident at all?" needs a second query inside the first one. SQL has tools for both: HAVING and subqueries.

## Picture

```text
rows --WHERE--> kept rows --GROUP BY--> groups --HAVING--> kept groups --SELECT--> output
       (a row test)                      (a group test, can use COUNT)

outer query:  SELECT hostname FROM servers
              WHERE id NOT IN ( inner query: SELECT server_id FROM incidents )
```

Text description: WHERE filters single rows before grouping. HAVING filters whole groups after grouping, so it can use COUNT or SUM. A subquery is a SELECT written inside another query. The inner query runs and gives a list or one value to the outer query.

## Example

```sql
SELECT s.hostname, COUNT(*) AS n
FROM servers s JOIN incidents i ON i.server_id = s.id
WHERE i.severity <= 2
GROUP BY s.id, s.hostname
HAVING COUNT(*) >= 2
ORDER BY n DESC;
```

```sql
SELECT hostname FROM servers s
WHERE NOT EXISTS (SELECT 1 FROM incidents i WHERE i.server_id = s.id);
```

```sql
SELECT id, CASE WHEN minutes_down IS NULL THEN 'unknown'
                WHEN minutes_down BETWEEN 0 AND 29 THEN 'short'
                ELSE 'long' END
FROM incidents;
```

## Common mistakes

- Writing `WHERE COUNT(*) > 1`. Use HAVING for aggregates.
- Using `NOT IN (SELECT ...)` when the inner list can contain NULL. The result is empty. Use NOT EXISTS or filter the NULLs.
- Writing `BETWEEN 10 AND 30` and forgetting both ends are included.
- Putting a broad CASE branch before a narrow one. The first match wins.
- Forgetting that a NULL value fails every comparison, and so falls to ELSE.

## Real-world use

Alert rules are HAVING queries: "more than 5 failures in an hour". Clean-up jobs use NOT EXISTS: "servers that never reported". Reports use CASE to turn numbers into labels.

## Summary

WHERE filters rows. HAVING filters groups. IN, EXISTS, and scalar subqueries use one query inside another. NOT IN breaks on NULL. CASE returns the first matching branch. BETWEEN includes both ends.
