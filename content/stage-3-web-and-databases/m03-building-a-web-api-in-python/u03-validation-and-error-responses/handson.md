# Hands-on lab: test 400 vs 422 responses with curl

Start a tiny validation server using Python's stdlib `http.server`:

```sh
python3 -c '
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return self._send(400, {"error": {"code": "invalid_json", "message": "Malformed JSON"}})
        if not isinstance(data, dict) or not str(data.get("title", "")).strip():
            return self._send(422, {"error": {"code": "validation_error", "fields": {"title": "required"}}})
        return self._send(201, {"title": data["title"].strip()})

    def _send(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("127.0.0.1", 8084), Handler).serve_forever()
'
```

In a second terminal, send broken JSON (400), missing title (422), and valid JSON (201):

```sh
curl -i -X POST http://127.0.0.1:8084/notes -d '{bad'
curl -i -X POST http://127.0.0.1:8084/notes -d '{"title": "   "}'
curl -i -X POST http://127.0.0.1:8084/notes -d '{"title": "Hello"}'
```

Verify you receive `400`, `422`, and `201` with structured JSON bodies. Stop the server with Ctrl+C.
