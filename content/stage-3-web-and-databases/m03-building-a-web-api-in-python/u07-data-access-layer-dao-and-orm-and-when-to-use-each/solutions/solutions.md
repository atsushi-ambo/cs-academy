# Solutions

## `find_node`

The DAO owns the SQL. The caller sees a row or None. Binding sends the name as a value.
A unique index on name lets the database find a row with O(log n) lookup work. A scan can take O(n).
Python holds one result row at a time here.

## `map_nodes`

Keep the row order so it matches the SQL result order. Build a new object for each row.
The loop costs O(n) time and the result uses O(n) space for n rows with fixed numbers of fields.

## `list_nodes`

Ask SQL to filter and sort in one statement. Iterate over the resulting cursor and map each row.
Without indexes, the database can scan n rows and sort k matches in O(n + k log k) time.
The Python result uses O(k) space for k fixed-size objects.

## Next practice

- A zone count with direct SQL
- A batch loader for node owners
