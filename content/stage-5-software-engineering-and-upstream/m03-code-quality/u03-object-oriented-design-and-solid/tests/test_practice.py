import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    setup = PRACTICE.with_name(name + "_setup.py")
    namespace = runpy.run_path(str(setup)) if setup.is_file() else {}
    return runpy.run_path(str(PRACTICE), init_globals=namespace)[name]


class PrefixformatterTests(unittest.TestCase):
    def test_prefixes_are_separate_and_reusable(self):
        make_formatter = load("PrefixFormatter")
        ops = make_formatter("ops: ")
        test = make_formatter("test: ")
        self.assertEqual(ops.format("db"), "ops: db")
        self.assertEqual(test.format("db"), "test: db")
        self.assertEqual(ops.format("cache"), "ops: cache")

    def test_empty_and_whitespace(self):
        make_formatter = load("PrefixFormatter")
        self.assertEqual(make_formatter("").format(""), "")
        self.assertEqual(make_formatter("x").format(""), "x")
        self.assertEqual(make_formatter("").format("  "), "  ")


class MemorysinkTests(unittest.TestCase):
    def test_records_each_write_in_order(self):
        sink = load("MemorySink")()
        self.assertEqual(sink.items, [])
        for text in ("db", "", "db", "web"):
            self.assertIsNone(sink.write(text))
        self.assertEqual(sink.items, ["db", "", "db", "web"])

    def test_instances_do_not_share_writes(self):
        make_sink = load("MemorySink")
        first = make_sink()
        second = make_sink()
        first.write("cache")
        self.assertEqual(second.items, [])
        self.assertEqual(first.items, ["cache"])


class AlertserviceTests(unittest.TestCase):
    def test_uses_supplied_interfaces_in_order(self):
        make_service = load("AlertService")
        calls = []

        class Formatter:
            def format(self, message):
                calls.append(("format", message))
                return message.upper()

        class Sink:
            def write(self, message):
                calls.append(("write", message))
                return 99

        service = make_service(Formatter(), Sink())
        self.assertIsNone(service.send("cache"))
        self.assertIsNone(service.send(""))
        self.assertEqual(calls, [("format", "cache"), ("write", "CACHE"),
                                 ("format", ""), ("write", "")])

    def test_new_formatter_needs_no_service_change(self):
        make_service = load("AlertService")

        class Formatter:
            def format(self, message):
                return "[" + message + "]"

        class Sink:
            def __init__(self):
                self.items = []

            def write(self, message):
                self.items.append(message)

        first, second = Sink(), Sink()
        make_service(Formatter(), second).send("down")
        self.assertEqual(first.items, [])
        self.assertEqual(second.items, ["[down]"])


if __name__ == "__main__":
    unittest.main()
