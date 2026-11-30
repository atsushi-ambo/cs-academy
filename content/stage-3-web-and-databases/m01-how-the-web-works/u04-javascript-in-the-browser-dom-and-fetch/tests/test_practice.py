import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SetLabel(unittest.TestCase):
    def test_existing_empty_label(self):
        labels = {"status": "", "other": "Idle"}
        self.assertIs(practice.set_label(labels, "status", "<b>up</b>"), True)
        self.assertEqual(labels, {"status": "<b>up</b>", "other": "Idle"})

    def test_missing_and_clear(self):
        labels = {"status": "old"}
        self.assertIs(practice.set_label(labels, "new", "more"), False)
        self.assertEqual(labels, {"status": "old"})
        self.assertIs(practice.set_label(labels, "status", ""), True)
        self.assertEqual(labels, {"status": ""})


class ReplyText(unittest.TestCase):
    def test_success_and_missing_field(self):
        data = {"status": "Up", "region": "east"}
        self.assertEqual(practice.reply_text(200, data), "Up")
        self.assertEqual(data, {"status": "Up", "region": "east"})
        self.assertEqual(practice.reply_text(299, {"status": ""}), "")
        self.assertEqual(practice.reply_text(204, {}), "No status")

    def test_errors_ignore_status_field(self):
        data = {"status": "Up"}
        self.assertEqual(practice.reply_text(None, data), "Offline")
        self.assertEqual(practice.reply_text(199, data), "HTTP 199")
        self.assertEqual(practice.reply_text(300, data), "HTTP 300")
        self.assertEqual(practice.reply_text(503, data), "HTTP 503")


class RefreshTrace(unittest.TestCase):
    def test_render_both_states(self):
        class LabelLog(dict):
            def __setitem__(self, key, value):
                self.events.append((key, value))
                super().__setitem__(key, value)

            def update(self, *args, **kwargs):
                for key, value in dict(*args, **kwargs).items():
                    self[key] = value

            def setdefault(self, key, default=None):
                if key not in self:
                    self[key] = default
                return self[key]

        labels = LabelLog(board="", other="old")
        labels.events = []
        self.assertEqual(practice.refresh_trace(labels, "board", "Offline"), ["Loading", "Offline"])
        self.assertEqual(labels.events, [("board", "Loading"), ("board", "Offline")])
        self.assertEqual(labels, {"board": "Offline", "other": "old"})

    def test_missing_and_repeated_text(self):
        labels = {"board": "old"}
        self.assertEqual(practice.refresh_trace(labels, "absent", "Up"), [])
        self.assertEqual(labels, {"board": "old"})
        self.assertEqual(practice.refresh_trace(labels, "board", "Loading"), ["Loading", "Loading"])
        self.assertEqual(labels, {"board": "Loading"})


if __name__ == "__main__":
    unittest.main()
