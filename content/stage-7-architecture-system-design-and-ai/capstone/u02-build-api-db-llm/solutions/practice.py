def init_and_upsert_ticket(conn, ticket_id, subject, body):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tickets ("
        "id TEXT PRIMARY KEY, "
        "subject TEXT NOT NULL, "
        "body TEXT NOT NULL, "
        "category TEXT NOT NULL)"
    )
    cur = conn.execute(
        "INSERT OR IGNORE INTO tickets (id, subject, body, category) VALUES (?, ?, ?, ?)",
        (ticket_id, subject, body, "general"),
    )
    conn.commit()
    return cur.rowcount == 1


def handle_create_ticket(conn, payload, llm_fn):
    import json

    if not isinstance(payload, dict):
        return 400, {"error": "invalid payload"}
    cleaned = {}
    for key in ("id", "subject", "body"):
        val = payload.get(key)
        if not isinstance(val, str) or not val.strip():
            return 400, {"error": "invalid payload"}
        cleaned[key] = val.strip()

    conn.execute(
        "CREATE TABLE IF NOT EXISTS tickets ("
        "id TEXT PRIMARY KEY, "
        "subject TEXT NOT NULL, "
        "body TEXT NOT NULL, "
        "category TEXT NOT NULL)"
    )
    row = conn.execute(
        "SELECT id, subject, body, category FROM tickets WHERE id = ?",
        (cleaned["id"],),
    ).fetchone()
    if row is not None:
        return 200, {"id": row[0], "subject": row[1], "body": row[2], "category": row[3]}

    allowed = {"billing", "bug", "access", "general"}
    category = "general"
    try:
        parsed = json.loads(llm_fn(cleaned["subject"], cleaned["body"]))
        if isinstance(parsed, dict) and parsed.get("category") in allowed:
            category = parsed["category"]
    except (TypeError, json.JSONDecodeError):
        category = "general"

    conn.execute(
        "INSERT INTO tickets (id, subject, body, category) VALUES (?, ?, ?, ?)",
        (cleaned["id"], cleaned["subject"], cleaned["body"], category),
    )
    conn.commit()
    return 201, {
        "id": cleaned["id"],
        "subject": cleaned["subject"],
        "body": cleaned["body"],
        "category": category,
    }


def evaluate_triage(cases, predict_fn):
    correct = 0
    mismatches = []
    for case in cases:
        predicted = predict_fn(case["subject"], case["body"])
        if predicted == case["expected"]:
            correct += 1
        else:
            mismatches.append(
                {
                    "subject": case["subject"],
                    "expected": case["expected"],
                    "predicted": predicted,
                }
            )
    total = len(cases)
    return {
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total, 4) if total else 0.0,
        "mismatches": mismatches,
    }
