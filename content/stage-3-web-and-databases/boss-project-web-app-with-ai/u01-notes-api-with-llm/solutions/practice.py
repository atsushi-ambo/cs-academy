def init_notes_db(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            summary TEXT
        )
        """
    )
    conn.commit()


def create_and_summarize_note(conn, payload, llm_client):
    if not isinstance(payload, dict):
        return 422, {"error": "payload must be a dict"}
    title = payload.get("title")
    body = payload.get("body")
    if not isinstance(title, str) or not title.strip() or len(title.strip()) > 100:
        return 422, {"error": "title must be a non-empty string up to 100 characters"}
    if not isinstance(body, str) or not body.strip():
        return 422, {"error": "body must be a non-empty string"}

    clean_title = title.strip()
    clean_body = body.strip()
    cur = conn.execute(
        "INSERT INTO notes (title, body, summary) VALUES (?, ?, NULL)",
        (clean_title, clean_body),
    )
    note_id = cur.lastrowid
    conn.commit()

    try:
        summary = llm_client(clean_title, clean_body)
    except Exception:
        return 502, {"error": "summarizer unavailable", "id": note_id}

    conn.execute("UPDATE notes SET summary = ? WHERE id = ?", (summary, note_id))
    conn.commit()
    return 201, {
        "id": note_id,
        "title": clean_title,
        "body": clean_body,
        "summary": summary,
    }


def render_notes_page(notes):
    import html

    items = []
    for note in notes:
        title = html.escape(str(note["title"]), quote=True)
        body = html.escape(str(note["body"]), quote=True)
        raw_summary = note.get("summary")
        summary = html.escape(str(raw_summary), quote=True) if raw_summary else "No summary yet"
        items.append(
            f"<article><h2>{title}</h2><p>{body}</p><p class=\"summary\">{summary}</p></article>"
        )
    content = "".join(items)
    return f"<!doctype html><html><body><h1>Notes</h1>{content}</body></html>"
