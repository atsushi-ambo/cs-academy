def run_orchestrated_saga(steps):
    completed = []
    completed_fns = []
    failed = None

    for name, forward_fn, compensate_fn in steps:
        ok = False
        try:
            ok = bool(forward_fn())
        except Exception:
            ok = False
        if ok:
            completed.append(name)
            completed_fns.append((name, compensate_fn))
        else:
            failed = name
            break

    if failed is None:
        return {
            "status": "committed",
            "completed": completed,
            "compensated": [],
            "failed": None,
        }

    compensated = []
    for name, compensate_fn in reversed(completed_fns):
        compensate_fn()
        compensated.append(name)
    return {
        "status": "compensated",
        "completed": completed,
        "compensated": compensated,
        "failed": failed,
    }


def record_order_with_outbox(conn, order_id, total_cents, event_type):
    import json
    import sqlite3

    payload = json.dumps({"order_id": order_id, "total_cents": total_cents}, sort_keys=True)
    try:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO orders (id, total_cents) VALUES (?, ?)",
            (order_id, total_cents),
        )
        conn.execute(
            "INSERT INTO outbox (aggregate_id, event_type, payload, published) VALUES (?, ?, ?, 0)",
            (order_id, event_type, payload),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        conn.rollback()
        return False


def relay_pending_outbox(conn, publish_fn, limit):
    if limit < 1:
        raise ValueError("invalid limit")

    rows = conn.execute(
        "SELECT id, aggregate_id, event_type, payload FROM outbox WHERE published = 0 ORDER BY id LIMIT ?",
        (limit,),
    ).fetchall()

    sent_ids = []
    failed_id = None
    for row_id, aggregate_id, event_type, payload in rows:
        event = {
            "id": row_id,
            "aggregate_id": aggregate_id,
            "event_type": event_type,
            "payload": payload,
        }
        try:
            ok = bool(publish_fn(event))
        except Exception:
            ok = False
        if not ok:
            failed_id = row_id
            break
        conn.execute("UPDATE outbox SET published = 1 WHERE id = ?", (row_id,))
        sent_ids.append(row_id)

    conn.commit()
    return sent_ids, failed_id
