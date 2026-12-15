def find_user_by_email(conn, email):
    return conn.execute(
        "SELECT id, email FROM users WHERE email = ?",
        (email,),
    ).fetchone()


def list_products_sorted(conn, sort_by="name", direction="asc"):
    allowed_cols = {"name": "name", "price": "price"}
    allowed_dirs = {"asc": "ASC", "desc": "DESC"}
    if sort_by not in allowed_cols or direction.lower() not in allowed_dirs:
        raise ValueError("invalid sort option")
    col = allowed_cols[sort_by]
    dir_sql = allowed_dirs[direction.lower()]
    return conn.execute(
        f"SELECT name, price FROM products ORDER BY {col} {dir_sql}, name ASC"
    ).fetchall()


def find_users_by_ids(conn, user_ids):
    ids = list(user_ids)
    if not ids:
        return []
    placeholders = ", ".join("?" for _ in ids)
    return conn.execute(
        f"SELECT id, name FROM users WHERE id IN ({placeholders}) ORDER BY id",
        tuple(ids),
    ).fetchall()
