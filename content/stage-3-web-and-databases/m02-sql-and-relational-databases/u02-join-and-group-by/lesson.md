# JOIN and GROUP BY

## Why

Real data is split over tables. A server row holds a team id, not the team name. To print "web-01 belongs to ops", you JOIN the two tables. To answer "how many deployments per team?", you GROUP rows and COUNT them.

## Picture

```text
teams            servers                     deployments
id name          id hostname team_id         id server_id status
 3 ops            1 web-01      3             1     1      ok
 2 data           3 db-01       2             2     1      failed
 4 security       6 lab-01      NULL          5     3      ok

INNER JOIN servers.team_id = teams.id
  web-01 -> ops     db-01 -> data       (lab-01 has no team: dropped)
LEFT JOIN from teams
  ops, data, security (security has no server: kept with NULL)
```

Text description: a join pairs each row of one table with the rows of another table where the ON test is true. INNER JOIN keeps only pairs. LEFT JOIN also keeps every left row that found no partner, and fills the right columns with NULL.

## Example

```sql
SELECT t.name, COUNT(d.id)
FROM teams t
LEFT JOIN servers s     ON s.team_id = t.id
LEFT JOIN deployments d ON d.server_id = s.id AND d.status = 'failed'
GROUP BY t.id, t.name
ORDER BY t.name;
```

Every team appears. Teams with no failed deployment show 0.

## Common mistakes

- Using INNER JOIN when you need "every server, even those with zero deployments".
- Using COUNT(*) after a LEFT JOIN. An unmatched row still counts as 1. Count a column from the right table: COUNT(d.id).
- Putting a right-table filter in WHERE after a LEFT JOIN. It removes the unmatched rows. Put it in the ON clause.
- Selecting a column that is not in GROUP BY and is not inside an aggregate. SQLite allows it but picks an arbitrary row.
- Forgetting that AVG and SUM skip NULL, and that SUM of nothing is NULL, not 0.

## Real-world use

Incident reports, cost reports, and "which team owns the noisy servers" dashboards are joins plus GROUP BY. Reviewers look for missing rows in the output more than for wrong numbers.

## Summary

JOIN pairs rows by an ON test. LEFT JOIN keeps unmatched left rows. GROUP BY makes one row per group. COUNT(*) counts rows, COUNT(col) counts non-NULL values.
