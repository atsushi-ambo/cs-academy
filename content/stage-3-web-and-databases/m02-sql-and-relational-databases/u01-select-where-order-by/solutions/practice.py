def servers_by_cores(db, env):
    sql = "SELECT hostname, cpu_cores FROM servers WHERE env = ? ORDER BY cpu_cores DESC, hostname"
    return db.execute(sql, (env,)).fetchall()


def top_servers(db, n):
    sql = "SELECT hostname FROM servers ORDER BY cpu_cores DESC, hostname LIMIT ?"
    return db.execute(sql, (n,)).fetchall()


def active_report(db, prefix, min_cores):
    pattern = prefix.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
    sql = (
        "SELECT hostname FROM servers "
        "WHERE hostname LIKE ? ESCAPE '!' AND cpu_cores >= ? AND retired_on IS NULL "
        "ORDER BY cpu_cores DESC, hostname"
    )
    return db.execute(sql, (pattern, min_cores)).fetchall()
