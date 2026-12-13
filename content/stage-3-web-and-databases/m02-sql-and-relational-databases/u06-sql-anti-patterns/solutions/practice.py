def normalize_tags(conn):
    rows = conn.execute("SELECT id, tags FROM raw_posts ORDER BY id").fetchall()
    for post_id, raw in rows:
        if not raw:
            continue
        seen = set()
        for piece in raw.split(","):
            tag = piece.strip()
            if tag and tag not in seen:
                seen.add(tag)
                conn.execute(
                    "INSERT INTO post_tags (post_id, tag) VALUES (?, ?)",
                    (post_id, tag),
                )
    conn.commit()


def author_post_counts(conn):
    return conn.execute(
        """
        SELECT a.name, COUNT(p.id)
        FROM authors a
        LEFT JOIN posts p ON p.author_id = a.id
        GROUP BY a.id, a.name
        ORDER BY a.name
        """
    ).fetchall()


def find_unassigned_tickets(conn):
    rows = conn.execute(
        "SELECT title FROM tickets WHERE assignee_id IS NULL ORDER BY title"
    ).fetchall()
    return [row[0] for row in rows]
