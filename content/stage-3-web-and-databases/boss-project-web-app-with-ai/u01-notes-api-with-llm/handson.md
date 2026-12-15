# Hands-on lab: run the notes API + HTML page locally

Run a self-contained stdlib notes server (using an offline mock summarizer by default) on `127.0.0.1:8085`:

```sh
python3 -c '
import html, json, sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, body TEXT, summary TEXT)")

def mock_llm(title, body):
    words = body.split()
    return f"Summary of {title}: " + " ".join(words[:6])

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/notes":
            return self._send(404, "application/json", json.dumps({"error": "not found"}))
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8")
        data = json.loads(raw)
        title, body = data.get("title", "").strip(), data.get("body", "").strip()
        if not title or not body:
            return self._send(422, "application/json", json.dumps({"error": "title and body required"}))
        summary = mock_llm(title, body)
        cur = conn.execute("INSERT INTO notes (title, body, summary) VALUES (?, ?, ?)", (title, body, summary))
        conn.commit()
        return self._send(201, "application/json", json.dumps({"id": cur.lastrowid, "title": title, "summary": summary}))

    def do_GET(self):
        rows = conn.execute("SELECT title, body, summary FROM notes ORDER BY id DESC").fetchall()
        cards = "".join(
            f"<article><h2>{html.escape(t, True)}</h2><p>{html.escape(b, True)}</p><em>{html.escape(s or \"\", True)}</em></article>"
            for t, b, s in rows
        )
        page = f"<!doctype html><html><body><h1>Notes</h1>{cards}</body></html>"
        return self._send(200, "text/html; charset=utf-8", page)

    def _send(self, status, ctype, text):
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(data)

HTTPServer(("127.0.0.1", 8085), Handler).serve_forever()
'
```

In a second terminal, post a note (including an `<script>` test string!) and inspect the escaped HTML page:

```sh
curl -i -X POST http://127.0.0.1:8085/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "Stage 3 <script>", "body": "Built a safe notes API with SQLite and an LLM summary."}'
curl -s http://127.0.0.1:8085/
```

Verify the POST returns `201` with a summary and the HTML page contains `&lt;script&gt;` (not a raw `<script>` tag). Stop the server with Ctrl+C.
