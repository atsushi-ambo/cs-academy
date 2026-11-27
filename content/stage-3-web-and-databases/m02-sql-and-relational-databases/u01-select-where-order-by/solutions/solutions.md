# SELECT, WHERE, ORDER BY

## `servers_by_cores`

WHERE keeps only the requested environment. ORDER BY then sorts by cores, biggest first, and uses the hostname to break ties. The env value is bound, so the SQL text never changes. Without an index SQLite scans every row, so time is O(n + k log k) and result space is O(k) for k matches.

## `top_servers`

Sort first, then LIMIT keeps the first n rows. A bound LIMIT works the same as a bound value. Without an index, SQLite still sorts the matching rows: O(n log n) time, with O(n) work space at worst and O(n) result space when n is large.

## `active_report`

Three conditions are joined with AND. The prefix becomes a LIKE pattern in Python (`prefix + "%"`), and the pattern is bound. `retired_on IS NULL` is the only correct test for a missing date. With no index, time is O(n + k log k) and result space is O(k).

## Next practice

LeetCode Explore: SQL (select and sort problems), HackerRank SQL "Basic Select" set. Write the query first, then run it on a toy table.
