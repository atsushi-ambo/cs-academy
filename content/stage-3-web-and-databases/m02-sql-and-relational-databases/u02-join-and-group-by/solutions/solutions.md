# JOIN and GROUP BY

## `servers_with_team`

An INNER JOIN keeps a server only when the ON test finds a team. A server with team_id NULL, or with an id that no team has, has no partner and is dropped. Without an index on teams.id, time is O(n x m) in the worst case for n servers and m teams, and result space is O(k) for k matches. SQLite often builds a temporary index, which brings it near O(n log m).

## `deployments_per_team`

Teams are the left side of both joins, so every team survives, even one with no servers or no deployments. COUNT(d.id) counts real deployment ids and skips the NULL that a LEFT JOIN leaves for an unmatched row. COUNT(*) would count that unmatched row as 1. GROUP BY t.id keeps two teams with the same name apart. Time is O(n log n) for the join and grouping in the common case, and space is O(g) for g groups.

## `team_summary`

The status test belongs in the ON clause of the second join. If it moved to WHERE, the unmatched rows (where d.status is NULL) would be removed and teams with no matching deployment would vanish. AVG ignores NULL durations, and AVG of no values is NULL, which Python shows as None. Time is O(n log n) and space is O(g) for g groups.

## Next practice

LeetCode Explore: SQL, join and aggregate problems; HackerRank SQL "Aggregation" and "Basic Join". Rewrite each query once with LEFT JOIN and once with INNER JOIN, and compare the row counts.
