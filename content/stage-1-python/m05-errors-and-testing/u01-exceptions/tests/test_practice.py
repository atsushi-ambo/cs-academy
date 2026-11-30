import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ParsePort(unittest.TestCase):
    def test_normal_and_boundaries(self):
        for text, port in [("8080", 8080), ("1", 1), ("65535", 65535), (" +80 ", 80)]:
            self.assertEqual(practice.parse_port(text), port)

    def test_invalid_text(self):
        for text in ["", "none", "2.5"]:
            with self.assertRaises(ValueError) as error:
                practice.parse_port(text)
            self.assertEqual(str(error.exception), "port must be an integer")

    def test_outside_range(self):
        for text in ["0", "65536", "-80"]:
            with self.assertRaises(ValueError) as error:
                practice.parse_port(text)
            self.assertEqual(str(error.exception), "port must be 1 to 65535")


class RecordAttempt(unittest.TestCase):
    def test_success(self):
        events = []

        def read():
            events.append("read")
            return "ok"

        self.assertEqual(practice.record_attempt(read, events), "ok")
        self.assertEqual(events, ["read", "finished"])

    def test_error_and_cleanup(self):
        events = ["previous"]
        original = TimeoutError("slow")

        def read():
            events.append("read")
            raise original

        with self.assertRaises(TimeoutError) as error:
            practice.record_attempt(read, events)
        self.assertIs(error.exception, original)
        self.assertEqual(events, ["previous", "read", "finished"])


class ReadWithRetry(unittest.TestCase):
    def check_success(self, failures, value):
        calls = 0

        def read():
            nonlocal calls
            calls += 1
            if calls <= failures:
                raise TimeoutError("slow")
            return value

        self.assertIs(practice.read_with_retry(read, 5), value)
        self.assertEqual(calls, failures + 1)

    def test_returns_first_result(self):
        self.check_success(0, object())

    def test_returns_result_after_retry(self):
        self.check_success(2, object())

    def test_none_is_a_successful_result(self):
        self.check_success(2, None)

    def test_exact_limit_and_final_error(self):
        for limit in [1, 3]:
            calls = []

            def read():
                error = TimeoutError("slow")
                calls.append(error)
                raise error

            with self.assertRaises(TimeoutError) as failure:
                practice.read_with_retry(read, limit)
            self.assertEqual(len(calls), limit)
            self.assertIs(failure.exception, calls[-1])

    def test_other_error_propagates_immediately(self):
        calls = []

        def read():
            calls.append("read")
            if len(calls) == 1:
                raise TimeoutError("slow")
            raise ValueError("invalid")

        with self.assertRaisesRegex(ValueError, "^invalid$"):
            practice.read_with_retry(read, 5)
        self.assertEqual(calls, ["read", "read"])


if __name__ == "__main__":
    unittest.main()
