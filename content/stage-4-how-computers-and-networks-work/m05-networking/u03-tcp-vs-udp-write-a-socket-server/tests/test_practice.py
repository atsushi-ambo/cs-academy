import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class StreamLines(unittest.TestCase):
    def test_split_and_combined(self):
        self.assertEqual(
            practice.stream_lines(["pi", "ng\nstat", "us\nqu"]), (["ping", "status"], "qu")
        )

    def test_empty(self):
        self.assertEqual(practice.stream_lines([]), ([], ""))

    def test_empty_message(self):
        self.assertEqual(practice.stream_lines(["\n"]), ([""], ""))

    def test_partial_only(self):
        self.assertEqual(practice.stream_lines(["pi", "ng", ""]), ([], "ping"))


class UdpReplies(unittest.TestCase):
    def test_different_senders(self):
        self.assertEqual(
            practice.udp_replies([(("a", 7), "one"), (("b", 7), "two")]),
            [(("a", 7), "ack:one"), (("b", 7), "ack:two")],
        )

    def test_duplicate_empty_datagrams(self):
        self.assertEqual(
            practice.udp_replies([(("a", 8), ""), (("a", 8), "")]),
            [(("a", 8), "ack:"), (("a", 8), "ack:")],
        )

    def test_no_packets(self):
        self.assertEqual(practice.udp_replies([]), [])


class TcpResponse(unittest.TestCase):
    def test_known(self):
        self.assertEqual(practice.tcp_response(["status"]), "OK\n")

    def test_mixed(self):
        self.assertEqual(
            practice.tcp_response(["stat", "status", " status", ""]), "ERR\nOK\nERR\nERR\n"
        )

    def test_no_lines(self):
        self.assertEqual(practice.tcp_response([]), "")


if __name__ == "__main__":
    unittest.main()
