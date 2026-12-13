# Hands-on lab: status codes, redirects, and cookies

Start a tiny local Python HTTP server in one terminal that sends a redirect and a cookie:

```sh
python3 -c '
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/old":
            self.send_response(302)
            self.send_header("Location", "/new")
            self.end_headers()
        elif self.path == "/login":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Set-Cookie", "sid=demo42; Path=/; HttpOnly")
            self.end_headers()
            self.wfile.write(b"logged in\n")
        else:
            cookie = self.headers.get("Cookie", "(none)")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"path={self.path} cookie={cookie}\n".encode())

HTTPServer(("127.0.0.1", 8082), Handler).serve_forever()
'
```

In a second terminal, inspect the redirect without and with `-L`:

```sh
curl -i http://127.0.0.1:8082/old
curl -i -L http://127.0.0.1:8082/old
```

Now save cookies to a jar with `-c` and send them back with `-b`:

```sh
jar=$(mktemp)
curl -i -c "$jar" http://127.0.0.1:8082/login
curl -i -b "$jar" http://127.0.0.1:8082/new
rm -f "$jar"
```

Verify you see `302 Found` with `Location: /new`, `Set-Cookie: sid=demo42; Path=/; HttpOnly`, and `cookie=sid=demo42` on the follow-up request. Stop the server with Ctrl+C.
