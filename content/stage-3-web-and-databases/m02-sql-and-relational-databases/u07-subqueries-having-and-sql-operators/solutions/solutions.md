# Subqueries, HAVING, and SQL operators

## `busy_servers`

WHERE cannot see an aggregate, because it runs before the groups exist. HAVING runs after GROUP BY, so it can test COUNT(*). The threshold is bound, so the SQL text never changes. Only servers with at least one incident reach the groups, because of the inner join. If the plan scans I incidents and seeks by the primary key of S servers, those lookups take O(I log(S + 1)). Grouping R joined rows can add O(R log R) time and O(R) temporary space. Sorting G result groups can add O(G log G) time and O(G) space.

## `servers_with_open_incident`

EXISTS asks "is there at least one matching row?" and stops at the first one. Each server appears once, even when it has several open incidents. A plain JOIN would repeat the server, and you would need DISTINCT. Without an index on incidents.server_id, the check scans incidents for each server: O(n x m) time in the worst case and O(k) result space.

## `downtime_bucket`

CASE tests its branches from top to bottom and returns the first match. A NULL value matches none of the BETWEEN tests. An IS NULL branch before ELSE gives it the label "unknown". BETWEEN includes both ends, so 29 is short and 30 is medium. With id as INTEGER PRIMARY KEY, the fixture can scan in id order without sorting. Time is O(n), with O(n) space for the result and O(1) extra work space for evaluating each row.

## `worst_teams`

Three tables are joined, the rows are grouped by team, and HAVING keeps teams whose total reaches the bound minimum. SUM skips NULL minutes. Incidents with no server, or servers with no team, are removed by the inner joins, because they belong to no team. If SQLite scans I incidents and seeks by the primary keys of S servers and T teams, the join costs O(I (log(S + 1) + log(T + 1))). A temporary tree to group R joined rows can add O(R log R) time and O(R) space. Sorting G qualifying teams can add O(G log G) time and O(G) space.

## Next practice

LeetCode Explore: SQL, "Having" and "Subqueries" problems; HackerRank SQL "Advanced Select". Rewrite one NOT IN query as NOT EXISTS and check that NULL no longer breaks it.
