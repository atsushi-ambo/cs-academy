def servers_with_team(db):
    sql = (
        "SELECT s.hostname, t.name FROM servers s "
        "INNER JOIN teams t ON t.id = s.team_id "
        "ORDER BY s.hostname"
    )
    return db.execute(sql).fetchall()


def deployments_per_team(db):
    sql = (
        "SELECT t.name, COUNT(d.id) AS n FROM teams t "
        "LEFT JOIN servers s ON s.team_id = t.id "
        "LEFT JOIN deployments d ON d.server_id = s.id "
        "GROUP BY t.id, t.name "
        "ORDER BY n DESC, t.name"
    )
    return db.execute(sql).fetchall()


def team_summary(db, status):
    sql = (
        "SELECT t.name, COUNT(d.id), AVG(d.duration_s) FROM teams t "
        "LEFT JOIN servers s ON s.team_id = t.id "
        "LEFT JOIN deployments d ON d.server_id = s.id AND d.status = ? "
        "GROUP BY t.id, t.name "
        "ORDER BY t.name"
    )
    return db.execute(sql, (status,)).fetchall()
