import ast
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def submission():
    setup = {}
    for name in ("alert", "readable_file"):
        path = PRACTICE.with_name(name + ".py")
        if path.is_file():
            setup.update(runpy.run_path(str(path)))
    return runpy.run_path(str(PRACTICE), init_globals=setup)


def load(name):
    return submission()[name]


def definition(name):
    tree = ast.parse(PRACTICE.read_text(encoding="utf-8"))
    return [node for node in tree.body if getattr(node, "name", None) == name][0]


class PageAlertTests(unittest.TestCase):
    def test_child_behavior(self):
        PageAlert = load("PageAlert")
        page = PageAlert("disk", "sam")
        self.assertEqual(page.text, "disk")
        self.assertEqual(page.oncall, "sam")
        self.assertEqual(page.severity(), 3)
        self.assertEqual(page.label(), "[3] disk -> sam")

    def test_child_is_substitutable_for_parent(self):
        namespace = submission()
        PageAlert, Alert = namespace["PageAlert"], namespace["Alert"]
        self.assertTrue(issubclass(PageAlert, Alert))
        alerts = [Alert("a"), PageAlert("b", "sam"), Alert("c")]
        self.assertEqual([alert.label() for alert in alerts], ["[1] a", "[3] b -> sam", "[1] c"])
        self.assertTrue(all(isinstance(alert, Alert) for alert in alerts))

    def test_objects_are_independent_and_parent_is_unchanged(self):
        namespace = submission()
        PageAlert, Alert = namespace["PageAlert"], namespace["Alert"]
        first = PageAlert("one", "a")
        second = PageAlert("two", "b")
        self.assertEqual((first.label(), second.label()), ("[3] one -> a", "[3] two -> b"))
        self.assertEqual(Alert("x").label(), "[1] x")

    def test_required_technique(self):
        namespace = submission()
        PageAlert, Alert = namespace["PageAlert"], namespace["Alert"]
        nodes = ast.walk(ast.parse(PRACTICE.read_text(encoding="utf-8")))
        self.assertTrue(any(isinstance(node, ast.Name) and node.id == "super" for node in nodes),
                        "Use super() to keep the parent behavior.")
        with patch.object(Alert, "__init__", autospec=True, side_effect=Alert.__init__) as init:
            page = PageAlert("disk", "sam")
            init.assert_called_once()
            self.assertEqual(init.call_args.args[:1], (page,))
        with patch.object(Alert, "label", autospec=True, return_value="parent label") as label:
            self.assertEqual(page.label(), "parent label -> sam")
            label.assert_called_once_with(page)


class BroadcastTests(unittest.TestCase):
    def test_polymorphic_dispatch(self):
        class Email:
            def send(self, text):
                return "email: " + text

        class Pager:
            def send(self, text):
                return "page: " + text

        class LoudPager(Pager):
            def send(self, text):
                return super().send(text).upper()

        self.assertEqual(load("broadcast")([Email(), Pager(), LoudPager()], "down"),
                         ["email: down", "page: down", "PAGE: DOWN"])

    def test_empty_and_single(self):
        class Echo:
            def send(self, text):
                return text

        self.assertEqual(load("broadcast")([], "x"), [])
        self.assertEqual(load("broadcast")([Echo()], "x"), ["x"])

    def test_failure_does_not_stop_the_rest(self):
        class Broken:
            def send(self, text):
                raise RuntimeError("boom")

        class Fine:
            def send(self, text):
                return "ok"

        self.assertEqual(load("broadcast")([Fine(), Broken(), Fine()], "x"), ["ok", "error: boom", "ok"])

    def test_input_list_is_not_changed(self):
        class Echo:
            def send(self, text):
                return text

        channels = [Echo(), Echo()]
        load("broadcast")(channels, "x")
        self.assertEqual(len(channels), 2)

    def test_required_technique(self):
        nodes = list(ast.walk(definition("broadcast")))
        names = {node.id for node in nodes if isinstance(node, ast.Name)}
        attrs = {node.attr for node in nodes if isinstance(node, ast.Attribute)}
        for banned in ("isinstance", "type", "issubclass"):
            self.assertNotIn(banned, names, "broadcast must not ask for the class of a channel.")
        self.assertNotIn("__class__", attrs)


class WritableFileTests(unittest.TestCase):
    def test_writable_appends(self):
        WritableFile = load("WritableFile")
        f = WritableFile("a")
        f.write("b")
        f.write("c")
        self.assertEqual(f.read(), "abc")
        empty = WritableFile()
        self.assertEqual(empty.read(), "")
        empty.write("x")
        self.assertEqual(empty.read(), "x")

    def test_substitutable_where_only_read_is_needed(self):
        namespace = submission()
        WritableFile, ReadableFile = namespace["WritableFile"], namespace["ReadableFile"]
        self.assertTrue(issubclass(WritableFile, ReadableFile))
        self.assertFalse(issubclass(ReadableFile, WritableFile))

        def read_all(files):
            return [f.read() for f in files]

        self.assertEqual(read_all([ReadableFile("a"), WritableFile("b")]), ["a", "b"])

    def test_read_is_inherited_and_readable_file_is_untouched(self):
        namespace = submission()
        WritableFile, ReadableFile = namespace["WritableFile"], namespace["ReadableFile"]
        self.assertNotIn("read", vars(WritableFile))
        self.assertFalse(hasattr(ReadableFile("x"), "write"))

    def test_files_do_not_share_text(self):
        WritableFile = load("WritableFile")
        first = WritableFile()
        second = WritableFile()
        first.write("x")
        self.assertEqual(second.read(), "")


if __name__ == "__main__":
    unittest.main()
