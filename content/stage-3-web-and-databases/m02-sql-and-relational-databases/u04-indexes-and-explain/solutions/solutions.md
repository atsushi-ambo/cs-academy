# Indexes and EXPLAIN

## `plan_kinds`

EXPLAIN QUERY PLAN returns rows, and the fourth column is the plan text. Its first word tells the story: SCAN reads every row, SEARCH uses an index, and USE marks an extra step such as a temporary sort. The text after the first word changes between SQLite versions, so only the first word is stable. The function does not run the query, so it changes nothing. Joining the SQL text is safe here only because the SQL is written by the program, never taken from users. Time is O(p) for p plan rows, and space is O(p).

## `create_host_index`

An index on server_id is a sorted copy of that column with a pointer to each row. SQLite jumps into it with a B-tree search, which is O(log n), instead of scanning n rows. Building the index costs O(n log n) once, and every later insert pays O(log n) more. IF NOT EXISTS makes a second call harmless.

## `create_latest_index`

The index has two columns, server_id first and deployed_at second. The first column handles the equality test. Inside one server_id the entries are already sorted by deployed_at, so ORDER BY deployed_at DESC LIMIT 1 can read the last entry and stop. No temporary sort is needed. The same index also serves a plain lookup by server_id, because server_id is its leftmost column. The lookup is O(log n).

## `add_needed_indexes`

Index 1 is (server_id, severity). It serves the query with both columns, and, as a leftmost prefix, the query with server_id alone. Index 2 is (opened_at), which serves the range query. Three indexes would work, but the extra one would slow every insert and use more space for no gain. Each index adds O(log n) work per write and O(n) space.

## Next practice

LeetCode Explore: SQL and HackerRank SQL "Advanced Join". Take any query you wrote in the earlier units, run EXPLAIN QUERY PLAN on it, and write down which column an index would need.
