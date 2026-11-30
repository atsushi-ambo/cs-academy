import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class LookupAddresses(unittest.TestCase):
    def test_exact_name_and_type(self):
        records = {("museum", "A"): ["192.0.2.1"], ("tickets.museum", "AAAA"): ["2001:db8::7"]}
        self.assertEqual(practice.lookup_addresses(records, "tickets.museum", "A"), [])
        self.assertEqual(practice.lookup_addresses(records, "tickets.museum", "AAAA"), ["2001:db8::7"])

    def test_keeps_order_and_copies(self):
        addresses = ["192.0.2.2", "192.0.2.1"]
        records = {("tickets", "A"): addresses}
        result = practice.lookup_addresses(records, "tickets", "A")
        self.assertEqual(result, addresses)
        result.append("192.0.2.3")
        self.assertEqual(addresses, ["192.0.2.2", "192.0.2.1"])

    def test_missing_fresh(self):
        first = practice.lookup_addresses({}, "tickets", "A")
        second = practice.lookup_addresses({}, "tickets", "A")
        self.assertEqual(first, [])
        self.assertIsNot(first, second)


class CertificateStatus(unittest.TestCase):
    def test_name_first(self):
        self.assertEqual(practice.certificate_status("tickets", ["museum"], 20, 10), "name mismatch")
        self.assertEqual(practice.certificate_status("tickets", [], 20, 25), "name mismatch")

    def test_expiry(self):
        self.assertEqual(practice.certificate_status("tickets", ["tickets"], 20, 20), "expired")
        self.assertEqual(practice.certificate_status("tickets", ["tickets"], 21, 20), "expired")

    def test_valid_later_name_and_unchanged(self):
        names = ["museum", "tickets"]
        self.assertEqual(practice.certificate_status("tickets", names, 19, 20), "valid")
        self.assertEqual(names, ["museum", "tickets"])


class ReleaseStatus(unittest.TestCase):
    def test_dns_first(self):
        self.assertEqual(practice.release_status([], [], True, 200), "dns")
        self.assertEqual(practice.release_status(["old", "new"], ["new"], False, None), "dns")
        self.assertEqual(practice.release_status(["v4"], ["v4", "v6"], True, 200), "dns")

    def test_tls_before_app(self):
        self.assertEqual(practice.release_status(["new"], ["new"], False, 503), "tls")

    def test_health(self):
        self.assertEqual(practice.release_status(["new"], ["new"], True, 503), "app")
        self.assertEqual(practice.release_status(["new"], ["new"], True, None), "app")

    def test_distinct_addresses_and_unchanged(self):
        answers = ["v6", "v4", "v4"]
        expected = ["v4", "v6"]
        self.assertEqual(practice.release_status(answers, expected, True, 200), "ready")
        self.assertEqual(answers, ["v6", "v4", "v4"])
        self.assertEqual(expected, ["v4", "v6"])
