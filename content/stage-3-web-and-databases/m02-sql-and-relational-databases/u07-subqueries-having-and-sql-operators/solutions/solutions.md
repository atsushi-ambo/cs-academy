# Subqueries, HAVING, and SQL operators

## `busy_servers`

WHERE cannot see an aggregate, because it runs before the groups exist. HAVING runs after GROUP BY, so it can test COUNT(*). The threshold is bound, so the SQL text never changes. Only servers with at least one incident reach the groups, because of the inner join. Time is O(n log n) for the join and grouping in the common case, and space is O(g) for g groups.

## `servers_with_open_incident`

EXISTS asks "is there at least one matching row?" and stops at the first one. Each server appears once, even when it has several open incidents. A plain JOIN would repeat the server, and you would need DISTINCT. Without an index on incidents.server_id, the check scans incidents for each server: O(n x m) time in the worst case and O(k) result space.

## `downtime_bucket`

CASE tests its branches from top to bottom and returns the first match. The NULL check has to come first. A NULL value fails every BETWEEN test, so it would fall into ELSE and be called "long". BETWEEN includes both ends, so 29 is short and 30 is medium. Time is O(n log n) for the sort and space is O(n) for the result.

## `worst_teams`

Three tables are joined, the rows are grouped by team, and HAVING keeps teams whose total reaches the bound minimum. SUM skips NULL minutes. Incidents with no server, or servers with no team, are removed by the inner joins, because they belong to no team. Time is O(n log n) and space is O(g) for g teams.

## Next practice

LeetCode Explore: SQL, "Having" and "Subqueries" problems; HackerRank SQL "Advanced Select". Rewrite one NOT IN query as NOT EXISTS and check that NULL no longer breaks it.
