# SQL anti-patterns

## Why

Queries that "seem to work" on ten test rows often break or crawl in production. Recognizing common SQL anti-patterns saves you from slow pages, silent wrong answers, and painful schema rewrites.

## 1. Comma-separated values in one column (Jaywalking)

Storing `"python,sql,web"` in a `tags` column makes indexing, uniqueness, and exact matching painful (`LIKE '%sql%'` also matches `nosql`). Use a **junction table** `post_tags(post_id, tag)` with one row per tag instead.

## 2. The N+1 query problem

Running `SELECT id, name FROM authors` (1 query) and then running `SELECT COUNT(*) FROM posts WHERE author_id = ?` inside a Python loop for each of N authors issues **N + 1** round trips. Replace the loop with a single `LEFT JOIN ... GROUP BY`:

```sql
SELECT a.name, COUNT(p.id)
FROM authors a
LEFT JOIN posts p ON p.author_id = a.id
GROUP BY a.id, a.name
ORDER BY a.name;
```

## 3. NULL comparison traps

SQL uses **three-valued logic** (`TRUE`, `FALSE`, `UNKNOWN`). `col = NULL` is never `TRUE`; it evaluates to `UNKNOWN`. Always use `IS NULL` or `IS NOT NULL`. Also remember `COUNT(*)` counts rows including NULLs, while `COUNT(col)` skips NULLs.

## 4. `SELECT *` and floats for money

- `SELECT *` breaks code that unpacks columns by position whenever a column is added or reordered, and wastes bandwidth fetching huge text columns you do not need. Use an **explicit column list**.
- Binary floats cannot represent `0.1 + 0.2 == 0.3` accurately. Store money as **integer cents** (or `NUMERIC`/`DECIMAL` in PostgreSQL).
