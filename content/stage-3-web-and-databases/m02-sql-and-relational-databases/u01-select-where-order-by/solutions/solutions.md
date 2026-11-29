# SELECT, WHERE, ORDER BY

## `servers_by_cores`

WHERE keeps only the requested environment. ORDER BY then sorts by cores, biggest first, and uses the hostname to break ties. The env value is bound, so the SQL text never changes. Without an index SQLite scans every row, so time is O(n + k log k) and result space is O(k) for k matches.

## `top_servers`

Sort first, then LIMIT keeps the first n rows. A bound LIMIT works the same as a bound value. With no ordering index and a positive limit L, SQLite can scan N rows and keep only the best K = min(N, L) rows in a temporary tree. This takes O(N log(K + 1)) time and O(K) space, including the result. A limit of zero returns immediately.

## `active_report`

Three conditions are joined with AND. The bound LIKE pattern ends in % to match any suffix. With ESCAPE '!', double literal ! and put ! before any literal % or _. SQLite's default LIKE folds ASCII letter case. `retired_on IS NULL` is the only correct test for a missing date. With no index, time is O(n + k log k) and result space is O(k).

## Next practice

LeetCode Explore: SQL (select and sort problems), HackerRank SQL "Basic Select" set. Write the query first, then run it on a toy table.
