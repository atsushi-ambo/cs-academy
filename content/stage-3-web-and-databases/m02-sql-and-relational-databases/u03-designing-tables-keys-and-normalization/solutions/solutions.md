# Designing tables: keys and normalization

## `create_teams`

INTEGER PRIMARY KEY makes id the row key, and SQLite fills it for you. NOT NULL UNIQUE on name rejects a missing or repeated name with sqlite3.IntegrityError. IF NOT EXISTS makes a second call harmless. Creating a table is O(1); each later insert pays O(log n) to update the unique index.

## `create_schema`

The foreign key rule needs PRAGMA foreign_keys = ON, and the default can vary by build. Set it explicitly on each connection before its first transaction. REFERENCES teams(id) stops a server from pointing at a team that does not exist, and the default action also stops you from deleting a team that still has servers. The CHECK requires typeof(cpu_cores) = 'integer' and cpu_cores > 0. SQLite first applies affinity, so a fractional value or nonnumeric text still fails. Time is O(1) to create and O(log n) per later insert, because the unique and key indexes are updated.

## `split_flat_table`

With one email per team name, DISTINCT collapses repeated team rows. If the source has conflicting emails, resolve them before copying. The servers copy joins back to teams to find the new team id. Teams must be inserted first, or the foreign key would reject the servers. Time is O(n log n) for the distinct step and O(n log t) for the join, and space is O(t) for t teams and O(n) for the new server rows.

## `add_server`

The team id comes from a subquery, so one statement does the lookup and the insert, and every value is bound. An unknown team gives NULL, and NOT NULL turns that into an IntegrityError. cursor.lastrowid is the id SQLite gave the new row. Time is O(log n) with the indexes.

## Next practice

HackerRank SQL, and LeetCode Explore: SQL, "Create and modify" style tasks. Draw a table on paper, list the keys, and ask: which column decides every other column?
