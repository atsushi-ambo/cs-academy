import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RouteRequest(unittest.TestCase):
    def test_redirect_even_when_file_exists(self):
        self.assertEqual(practice.route_request("/api", {"/api": ""}), "redirect")

    def test_proxy_precedes_files(self):
        self.assertEqual(practice.route_request("/api/", {}), "proxy")
        self.assertEqual(practice.route_request("/api/a", {"/api/a": "a"}), "proxy")

    def test_static_empty_and_similar_name(self):
        files = {"/apiary.html": ""}
        self.assertEqual(practice.route_request("/apiary.html", files), "static")
        self.assertEqual(files, {"/apiary.html": ""})

    def test_missing(self):
        self.assertEqual(practice.route_request("/hours.html", {}), "missing")


class UpstreamPath(unittest.TestCase):
    def test_replace_one_prefix(self):
        self.assertEqual(practice.upstream_path("/api/api/now", True), "/api/now")

    def test_empty_suffix(self):
        self.assertEqual(practice.upstream_path("/api/", True), "/")

    def test_preserve(self):
        self.assertEqual(practice.upstream_path("/api/v2/now", False), "/api/v2/now")


class ClientStatus(unittest.TestCase):
    def test_local(self):
        self.assertEqual(practice.client_status("static", "timeout", None), 200)
        self.assertEqual(practice.client_status("missing", "reply", 200), 404)
        self.assertEqual(practice.client_status("redirect", "refused", None), 308)

    def test_proxy_errors(self):
        self.assertEqual(practice.client_status("proxy", "refused", None), 502)
        self.assertEqual(practice.client_status("proxy", "timeout", None), 504)

    def test_proxy_replies(self):
        codes = [200, 204, 404, 503]
        observed = [practice.client_status("proxy", "reply", code) for code in codes]
        self.assertEqual(observed, codes)
