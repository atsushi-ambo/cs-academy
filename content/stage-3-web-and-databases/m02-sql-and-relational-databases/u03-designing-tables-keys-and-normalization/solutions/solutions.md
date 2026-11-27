# Designing tables: keys and normalization

## `create_teams`

INTEGER PRIMARY KEY makes id the row key, and SQLite fills it for you. NOT NULL UNIQUE on name rejects a missing or repeated name with sqlite3.IntegrityError. IF NOT EXISTS makes a second call harmless. Creating a table is O(1); each later insert pays O(log n) to update the unique index.

## `create_schema`

The foreign key rule needs PRAGMA foreign_keys = ON, and SQLite turns it off again for every new connection, so the setup code must run it. REFERENCES teams(id) stops a server from pointing at a team that does not exist, and the default action also stops you from deleting a team that still has servers. CHECK (cpu_cores > 0) rejects zero and negative sizes. Time is O(1) to create and O(log n) per later insert, because the unique and key indexes are updated.

## `split_flat_table`

DISTINCT collapses the repeated team rows, so each team is stored once. The servers copy joins back to teams to find the new team id. Teams must be inserted first, or the foreign key would reject the servers. Time is O(n log n) for the distinct step and O(n log t) for the join, and space is O(t) for t teams and O(n) for the new server rows.

## `add_server`

The team id comes from a subquery, so one statement does the lookup and the insert, and every value is bound. An unknown team gives NULL, and NOT NULL turns that into an IntegrityError. cursor.lastrowid is the id SQLite gave the new row. Time is O(log n) with the indexes.

## Next practice

HackerRank SQL, and LeetCode Explore: SQL, "Create and modify" style tasks. Draw a table on paper, list the keys, and ask: which column decides every other column?
