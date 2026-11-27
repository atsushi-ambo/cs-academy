def plan_kinds(db, sql, params=()):
    rows = db.execute("EXPLAIN QUERY PLAN " + sql, params).fetchall()
    return [row[3].split()[0] for row in rows]


def create_host_index(db):
    db.execute("CREATE INDEX IF NOT EXISTS idx_deployments_server ON deployments (server_id)")


def create_latest_index(db):
    db.execute("CREATE INDEX IF NOT EXISTS idx_deployments_server_time ON deployments (server_id, deployed_at)")


def add_needed_indexes(db):
    db.execute("CREATE INDEX IF NOT EXISTS idx_incidents_server_severity ON incidents (server_id, severity)")
    db.execute("CREATE INDEX IF NOT EXISTS idx_incidents_opened ON incidents (opened_at)")
