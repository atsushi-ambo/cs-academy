def transfer_funds(conn, src, dst, amount):
    if amount <= 0:
        raise ValueError("amount must be positive")
    try:
        cur = conn.execute(
            "UPDATE accounts SET balance = balance - ? WHERE id = ? AND balance >= ?",
            (amount, src, amount),
        )
        if cur.rowcount != 1:
            raise ValueError("insufficient funds or missing source")
        cur2 = conn.execute(
            "UPDATE accounts SET balance = balance + ? WHERE id = ?",
            (amount, dst),
        )
        if cur2.rowcount != 1:
            raise ValueError("missing destination")
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def withdraw_if_enough(conn, account_id, amount):
    if amount <= 0:
        return False
    cur = conn.execute(
        "UPDATE accounts SET balance = balance - ? WHERE id = ? AND balance >= ?",
        (amount, account_id, amount),
    )
    conn.commit()
    return cur.rowcount == 1


def batch_insert_atomic(conn, rows):
    import sqlite3

    try:
        for name, amount in rows:
            conn.execute("INSERT INTO ledger (name, amount) VALUES (?, ?)", (name, amount))
        conn.commit()
        return True
    except sqlite3.Error:
        conn.rollback()
        return False
