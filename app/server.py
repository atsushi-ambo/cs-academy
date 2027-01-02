import json
import logging
import os
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore
from urllib.parse import parse_qs

from .ai import AIError
from .content import ROOT
from .learning import RequestError, expect, fields

MAX_BODY = 128 * 1024
HOST = "127.0.0.1"
PORT = 4350
TEST_PORT = 4356
WEB = ROOT / "web"
ALLOWED_HOST_PATTERN = re.compile(r"[a-zA-Z0-9.-]+(?::[0-9]{1,5})?")
STATIC = {
    "/": ("index.html", "text/html"),
    "/app.css": ("app.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
    "/editor.js": ("editor.js", "text/javascript"),
    "/lab.js": ("lab.js", "text/javascript"),
    "/markdown.js": ("markdown.js", "text/javascript"),
    "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
    "/icon.svg": ("icon.svg", "image/svg+xml"),
}
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "manifest-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; "
       "frame-ancestors 'none'")
GET_ROUTES = {
    "/api/today": "today",
    "/api/analytics": "analytics",
    "/api/path": "path",
    "/api/play": "step_view",
    "/api/reviews": "reviews",
    "/api/placement": "placement",
    "/api/reference": "reference",
    "/api/vocab": "vocab",
    "/api/mock": "mock_quiz",
    "/api/mock/interview": "mock_interview",
    "/api/slides": "slides_search",
    "/api/lab": "lab_info",
}
POST_ROUTES = {
    "/api/play": "play",
    "/api/review": "review",
    "/api/placement": "place",
    "/api/placement/skip": "skip",
    "/api/bookmark": "toggle_bookmark",
    "/api/note": "save_unit_note",
    "/api/mock/run": "mock_run",
    "/api/lab/python": "lab_python",
    "/api/lab/trace": "lab_trace",
    "/api/lab/sql": "lab_sql",
}
AI_GET_ROUTES = {
    "/api/ai/status": "ai_status",
    "/api/ai/library": "ai_library",
    "/api/ai/unit": "ai_unit",
}
AI_POST_ROUTES = {
    "/api/ai/settings": "ai_save_settings",
    "/api/ai/test": "ai_test",
    "/api/ai/ask": "ai_ask",
    "/api/ai/clear": "ai_clear",
    "/api/ai/supplement": "ai_supplement",
    "/api/ai/supplement/delete": "ai_delete_supplement",
    "/api/ai/generate": "ai_generate_drill",
    "/api/ai/drill/complete": "ai_complete_drill",
    "/api/ai/drill/delete": "ai_delete_drill",
    "/api/ai/drill/run": "ai_run_drill",
    "/api/ai/review": "ai_review",
}


def unique_object(pairs):
    body = dict(pairs)
    if len(body) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return body


def invalid_constant(_):
    raise ValueError("Non-JSON number")


def parse_allowed_hosts(raw):
    hosts = []
    for entry in (raw or "").split(","):
        host = entry.strip()
        if not host:
            continue
        if not ALLOWED_HOST_PATTERN.fullmatch(host) or ".." in host:
            raise ValueError(f"Invalid allowed host: {host}")
        if host not in hosts:
            hosts.append(host)
    return tuple(hosts)


def handler_for(learning, port, extra_hosts=None):
    local_hosts = (f"{HOST}:{port}", f"localhost:{port}")
    remote_hosts = (
        parse_allowed_hosts(os.environ.get("CS_ACADEMY_ALLOWED_HOSTS", ""))
        if extra_hosts is None else parse_allowed_hosts(",".join(extra_hosts))
    )
    allowed_hosts = (*local_hosts, *remote_hosts)

    class Handler(BaseHTTPRequestHandler):
        server_version = "CS-Academy"
        sys_version = ""

        def log_message(self, *_):
            pass

        def check_host(self):
            expect(self.headers.get_all("Host") in [[host] for host in allowed_hosts],
                   "Host rejected", 403)

        def read_body(self):
            host = self.headers["Host"]
            allowed_origins = [[f"http://{host}"]]
            if host in remote_hosts:
                allowed_origins.append([f"https://{host}"])
            elif remote_hosts:
                for remote in remote_hosts:
                    allowed_origins.append([f"https://{remote}"])
                    allowed_origins.append([f"http://{remote}"])
            expect(self.headers.get_all("Origin") in allowed_origins, "Origin rejected", 403)
            expect(self.headers.get_all("X-CS-Academy") == ["1"], "Required header missing", 403)
            expect(not self.headers.get_all("Transfer-Encoding"), "Unsupported transfer encoding")
            lengths = self.headers.get_all("Content-Length") or []
            expect(len(lengths) == 1 and re.fullmatch(r"[0-9]{1,10}", lengths[0]),
                   "Invalid content length")
            size = int(lengths[0])
            expect(size <= MAX_BODY, "Request body exceeds the size limit", 413)
            expect(self.headers.get_all("Content-Type") == ["application/json"],
                   "Expected application/json", 415)
            raw = self.rfile.read(size)
            expect(len(raw) == size, "Incomplete request body")
            try:
                body = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                                  parse_constant=invalid_constant)
            except (ValueError, RecursionError) as error:
                raise RequestError("Invalid JSON") from error
            expect(type(body) is dict, "Expected a JSON object")
            return body

        def send_payload(self, status, content, content_type):
            self.send_response(status)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", CSP)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(content)

        def json_response(self, status, body):
            self.send_payload(status, json.dumps(body, ensure_ascii=True).encode(), "application/json")

        def get(self):
            path, separator, query = self.path.partition("?")
            if self.path == "/api/backups":
                with learning.store.locked():
                    return {"backups": learning.store.backups_list()}
            ai_method = AI_GET_ROUTES.get(path)
            if ai_method is not None:
                if path == "/api/ai/unit":
                    params = parse_qs(query, keep_blank_values=True, strict_parsing=True, max_num_fields=1)
                    fields(params, "unit")
                    expect(len(params["unit"]) == 1, "Duplicate query field")
                    return learning.ai_unit(params["unit"][0])
                expect(not separator, "Unexpected query")
                return getattr(learning, ai_method)()
            route = GET_ROUTES.get(path)
            if route is None:
                status = 405 if path in POST_ROUTES or path in AI_POST_ROUTES or path in {
                    "/api/backup", "/api/restore",
                } else 404
                raise RequestError("Route unavailable for GET", status)
            with learning.store.transaction() as db:
                method = getattr(learning, route)
                if route in {"step_view", "placement", "reference"}:
                    params = parse_qs(query, keep_blank_values=True, strict_parsing=True,
                                      max_num_fields=2)
                    if route == "step_view" and "step" in params:
                        fields(params, "unit", "step")
                    else:
                        fields(params, "unit")
                    expect(all(len(values) == 1 for values in params.values()),
                           "Duplicate query field")
                    if route == "step_view":
                        return method(db, params["unit"][0], params.get("step", [None])[0])
                    return method(db, params["unit"][0])
                if route == "mock_quiz":
                    params = parse_qs(query, keep_blank_values=True, strict_parsing=True,
                                      max_num_fields=3) if query else {}
                    expect(set(params) <= {"stage", "count", "mode"}, "Invalid query fields")
                    expect(all(len(values) == 1 for values in params.values()), "Duplicate query field")
                    return method(
                        db,
                        params.get("stage", ["all"])[0],
                        params.get("count", ["5"])[0],
                        params.get("mode", ["random"])[0],
                    )
                if route == "mock_interview":
                    params = parse_qs(query, keep_blank_values=True, strict_parsing=True,
                                      max_num_fields=2) if query else {}
                    expect(set(params) <= {"kind", "stage"}, "Invalid query fields")
                    expect(all(len(values) == 1 for values in params.values()), "Duplicate query field")
                    return method(db, params.get("kind", ["coding"])[0], params.get("stage", ["all"])[0])
                if route == "slides_search":
                    params = parse_qs(query, keep_blank_values=True, strict_parsing=True,
                                      max_num_fields=2) if query else {}
                    expect(set(params) <= {"q", "stage"}, "Invalid query fields")
                    expect(all(len(values) == 1 for values in params.values()), "Duplicate query field")
                    return method(db, params.get("q", [""])[0], params.get("stage", ["all"])[0])
                expect(not separator, "Unexpected query")
                if route in {"today", "reviews", "analytics"}:
                    return method(db, learning.clock())
                return method(db)

        def post(self, body):
            if self.path == "/api/backup":
                fields(body)
                return {"backup": learning.store.backup()}
            if self.path == "/api/restore":
                fields(body, "backup", "confirm")
                expect(isinstance(body["backup"], str) and body["confirm"] is True,
                       "Select a backup and confirm the restore")
                return {"saved_previous": learning.store.restore(body["backup"])}
            ai_method = AI_POST_ROUTES.get(self.path)
            if ai_method is not None:
                return getattr(learning, ai_method)(body)
            route = POST_ROUTES.get(self.path)
            if route is None:
                status = 405 if self.path in GET_ROUTES or self.path in AI_GET_ROUTES or self.path == "/api/backups" else 404
                raise RequestError("Unknown POST route", status)
            with learning.store.transaction() as db:
                return getattr(learning, route)(db, body, learning.clock())

        def dispatch(self, is_post):
            try:
                self.check_host()
                if not is_post and self.path in STATIC:
                    filename, kind = STATIC[self.path]
                    self.send_payload(200, (WEB / filename).read_bytes(), kind)
                    return
                result = self.post(self.read_body()) if is_post else self.get()
                status = 503 if (result.get("status") == "unavailable"
                                 or result.get("execution", {}).get("status") == "unavailable") else 200
                self.json_response(status, result)
            except (RequestError, AIError) as error:
                self.json_response(error.status, {"error": str(error)})
            except ValueError as error:
                self.json_response(400, {"error": str(error)})
            except (BrokenPipeError, ConnectionResetError, TimeoutError):
                return
            except (OSError, sqlite3.Error):
                logging.exception("Local storage operation failed")
                self.json_response(500, {"error": "Storage operation failed. Check the server terminal."})

        def do_GET(self):
            self.dispatch(False)

        def do_POST(self):
            self.dispatch(True)

    return Handler


class Server(ThreadingHTTPServer):
    daemon_threads = False

    def __init__(self, learning, *, test=False, extra_hosts=None):
        port = TEST_PORT if test else PORT
        self.slots = BoundedSemaphore(12)
        super().__init__((HOST, port), handler_for(learning, port, extra_hosts=extra_hosts))

    def get_request(self):
        client, address = super().get_request()
        client.settimeout(120)
        return client, address

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()
