import ast
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


class Alert:
    def __init__(self, text):
        self.text = text

    def severity(self):
        return 1

    def label(self):
        return "[" + str(self.severity()) + "] " + self.text


class ReadableFile:
    def __init__(self, text=""):
        self._text = text

    def read(self):
        return self._text


def load(name, **given):
    namespace = {"Alert": Alert, "ReadableFile": ReadableFile}
    exec(compile(PRACTICE.read_text(encoding="utf-8"), str(PRACTICE), "exec"), namespace)
    return namespace[name]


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
        PageAlert = load("PageAlert")
        self.assertTrue(issubclass(PageAlert, Alert))
        alerts = [Alert("a"), PageAlert("b", "sam"), Alert("c")]
        self.assertEqual([alert.label() for alert in alerts], ["[1] a", "[3] b -> sam", "[1] c"])
        self.assertTrue(all(isinstance(alert, Alert) for alert in alerts))

    def test_objects_are_independent_and_parent_is_unchanged(self):
        PageAlert = load("PageAlert")
        first = PageAlert("one", "a")
        second = PageAlert("two", "b")
        self.assertEqual((first.label(), second.label()), ("[3] one -> a", "[3] two -> b"))
        self.assertEqual(Alert("x").label(), "[1] x")

    def test_required_technique(self):
        nodes = list(ast.walk(definition("PageAlert")))
        supers = [node for node in nodes if isinstance(node, ast.Call)
                  and isinstance(node.func, ast.Name) and node.func.id == "super"]
        self.assertGreaterEqual(len(supers), 2, "PageAlert must call super() in __init__ and in label.")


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
        WritableFile = load("WritableFile")
        self.assertTrue(issubclass(WritableFile, ReadableFile))
        self.assertFalse(issubclass(ReadableFile, WritableFile))

        def read_all(files):
            return [f.read() for f in files]

        self.assertEqual(read_all([ReadableFile("a"), WritableFile("b")]), ["a", "b"])

    def test_read_is_inherited_and_readable_file_is_untouched(self):
        WritableFile = load("WritableFile")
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
