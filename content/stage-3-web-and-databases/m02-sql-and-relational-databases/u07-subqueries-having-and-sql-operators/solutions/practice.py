def busy_servers(db, min_incidents):
    sql = (
        "SELECT s.hostname, COUNT(*) AS n FROM servers s "
        "JOIN incidents i ON i.server_id = s.id "
        "GROUP BY s.id, s.hostname "
        "HAVING COUNT(*) >= ? "
        "ORDER BY n DESC, s.hostname"
    )
    return db.execute(sql, (min_incidents,)).fetchall()


def servers_with_open_incident(db):
    sql = (
        "SELECT s.hostname FROM servers s "
        "WHERE EXISTS (SELECT 1 FROM incidents i WHERE i.server_id = s.id AND i.resolved_at IS NULL) "
        "ORDER BY s.hostname"
    )
    return db.execute(sql).fetchall()


def downtime_bucket(db):
    sql = (
        "SELECT id, CASE "
        "WHEN minutes_down IS NULL THEN 'unknown' "
        "WHEN minutes_down BETWEEN 0 AND 29 THEN 'short' "
        "WHEN minutes_down BETWEEN 30 AND 99 THEN 'medium' "
        "ELSE 'long' END "
        "FROM incidents ORDER BY id"
    )
    return db.execute(sql).fetchall()


def worst_teams(db, min_minutes):
    sql = (
        "SELECT t.name, SUM(i.minutes_down) AS total FROM incidents i "
        "JOIN servers s ON s.id = i.server_id "
        "JOIN teams t ON t.id = s.team_id "
        "GROUP BY t.id, t.name "
        "HAVING SUM(i.minutes_down) >= ? "
        "ORDER BY total DESC, t.name"
    )
    return db.execute(sql, (min_minutes,)).fetchall()
