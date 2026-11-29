def create_teams(db):
    db.execute(
        "CREATE TABLE IF NOT EXISTS teams ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL UNIQUE)"
    )


def create_schema(db):
    db.execute("PRAGMA foreign_keys = ON")
    db.execute(
        "CREATE TABLE IF NOT EXISTS teams ("
        "id INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL UNIQUE)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS servers ("
        "id INTEGER PRIMARY KEY, "
        "hostname TEXT NOT NULL UNIQUE, "
        "team_id INTEGER NOT NULL REFERENCES teams(id), "
        "cpu_cores INTEGER NOT NULL CHECK (typeof(cpu_cores) = 'integer' AND cpu_cores > 0))"
    )


def split_flat_table(db):
    db.execute("INSERT INTO teams (name, email) SELECT DISTINCT team_name, team_email FROM server_flat")
    db.execute(
        "INSERT INTO servers (hostname, env, team_id) "
        "SELECT f.hostname, f.env, t.id FROM server_flat f JOIN teams t ON t.name = f.team_name"
    )


def add_server(db, hostname, team_name, cpu_cores):
    cursor = db.execute(
        "INSERT INTO servers (hostname, team_id, cpu_cores) "
        "VALUES (?, (SELECT id FROM teams WHERE name = ?), ?)",
        (hostname, team_name, cpu_cores),
    )
    return cursor.lastrowid
