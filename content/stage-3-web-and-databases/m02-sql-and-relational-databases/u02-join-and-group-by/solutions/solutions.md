# JOIN and GROUP BY

## `servers_with_team`

An INNER JOIN keeps a server only when the ON test finds a team. A server with team_id NULL, or with an id that no team has, has no partner and is dropped. If the plan scans N servers and seeks into the primary key of M teams, the join takes O(N log(M + 1) + K) time for K matches. If ORDER BY needs a temporary sort, add O(K log K) time and O(K) space.

## `deployments_per_team`

Teams are the left side of both joins, so every team survives, even one with no servers or no deployments. COUNT(d.id) counts real deployment ids and skips the NULL that a LEFT JOIN leaves for an unmatched row. COUNT(*) would count that unmatched row as 1. GROUP BY t.id keeps two teams with the same name apart. With join indexes, T teams seek into S servers, then J server-side rows seek into D deployments. With R final joined rows, the join costs O(T log(S + 1) + J log(D + 1) + R). If SQLite needs a temporary tree to group, it can add O(R log R) time and O(R) space. Sorting G groups can add O(G log G) time and O(G) space.

## `team_summary`

The status test belongs in the ON clause of the second join. If it moved to WHERE, the unmatched rows (where d.status is NULL) would be removed and teams with no matching deployment would vanish. AVG ignores NULL durations, and AVG of no values is NULL, which Python shows as None. The indexed joins and temporary grouping have the same cost model as deployments_per_team. Here R counts joined rows after applying the status condition.

## Next practice

LeetCode Explore: SQL, join and aggregate problems; HackerRank SQL "Aggregation" and "Basic Join". Rewrite each query once with LEFT JOIN and once with INNER JOIN, and compare the row counts.
