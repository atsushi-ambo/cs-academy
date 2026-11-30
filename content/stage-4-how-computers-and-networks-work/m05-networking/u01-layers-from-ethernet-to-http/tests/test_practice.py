import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class WrapLayers(unittest.TestCase):
    def test_two_labels(self):
        self.assertEqual(practice.wrap_layers("GET", ["TCP", "IP"]), ("IP", ("TCP", "GET")))

    def test_no_labels(self):
        self.assertEqual(practice.wrap_layers("", []), "")

    def test_full_path(self):
        self.assertEqual(
            practice.wrap_layers("reply", ["HTTP", "TCP", "IP", "Ethernet"]),
            ("Ethernet", ("IP", ("TCP", ("HTTP", "reply")))),
        )


class ReadStatus(unittest.TestCase):
    def test_headers(self):
        self.assertEqual(practice.read_status("HTTP/1.1 204 No Content"), "204")

    def test_short_line(self):
        self.assertEqual(practice.read_status("HTTP/1.1"), None)

    def test_transport_message(self):
        self.assertEqual(practice.read_status("curl: (7) Failed to connect"), None)

    def test_empty(self):
        self.assertEqual(practice.read_status(""), None)


class FirstFailed(unittest.TestCase):
    def test_ip_failure(self):
        self.assertEqual(practice.first_failed([True, False, True, True]), "IP")

    def test_ip_before_tcp(self):
        self.assertEqual(practice.first_failed([True, False, False, True]), "IP")

    def test_multiple_failures(self):
        self.assertEqual(practice.first_failed([True, True, False, False]), "TCP")

    def test_all_pass(self):
        self.assertEqual(practice.first_failed([True, True, True, True]), "OK")

    def test_lowest(self):
        self.assertEqual(practice.first_failed([False, False, True, True]), "link")

    def test_highest(self):
        self.assertEqual(practice.first_failed([True, True, True, False]), "HTTP")


if __name__ == "__main__":
    unittest.main()
