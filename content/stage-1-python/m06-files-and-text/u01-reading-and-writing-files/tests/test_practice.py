import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FileCase(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "shift.txt"

    def prepare(self, text):
        self.path.write_bytes(text.encode("utf-8"))


class ReadNote(FileCase):
    def test_empty(self):
        self.prepare("")
        self.assertEqual(practice.read_note(self.path), "")

    def test_utf8_and_spaces(self):
        self.prepare(" 夜 \r\n")
        self.assertEqual(practice.read_note(self.path), " 夜 \n")
        self.assertEqual(self.path.read_bytes(), " 夜 \r\n".encode("utf-8"))


class CountPrefix(FileCase):
    def test_empty_and_one_line(self):
        self.prepare("")
        self.assertEqual(practice.count_prefix(self.path, ""), 0)
        self.prepare("WARN fan")
        self.assertEqual(practice.count_prefix(self.path, "WARN "), 1)

    def test_duplicates_and_exact_prefix(self):
        text = "WARN fan\r\nWARNING fan\n WARN fan\n\nWARN fan"
        self.prepare(text)
        self.assertEqual(practice.count_prefix(self.path, "WARN "), 2)
        self.assertEqual(practice.count_prefix(self.path, ""), 5)
        self.assertEqual(self.path.read_bytes(), text.encode("utf-8"))


class ReplaceReport(FileCase):
    def test_create_and_replace_empty(self):
        self.assertIsNone(practice.replace_report(self.path, "夜\n"))
        self.assertEqual(self.path.read_bytes(), "夜\n".encode("utf-8"))
        practice.replace_report(self.path, "")
        self.assertEqual(self.path.read_bytes(), b"")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_old_file_keeps_its_content(self):
        self.prepare("old")
        old_file = self.path.with_name("old-link.txt")
        os.link(self.path, old_file)
        practice.replace_report(self.path, "new")
        self.assertEqual(old_file.read_text(encoding="utf-8"), "old")
        self.assertEqual(self.path.read_text(encoding="utf-8"), "new")
        self.assertEqual(set(self.path.parent.iterdir()), {self.path, old_file})

    @unittest.skipUnless(os.name == "posix", "POSIX file permissions")
    def test_private_report_stays_private(self):
        self.prepare("old")
        self.path.chmod(0o600)
        old_mask = os.umask(0o022)
        try:
            practice.replace_report(self.path, "new")
        finally:
            os.umask(old_mask)
        self.assertEqual(self.path.read_bytes(), b"new")
        self.assertEqual(self.path.stat().st_mode & 0o077, 0)

    def test_failed_encoding_keeps_target_and_cleans_up(self):
        self.prepare("old")
        with self.assertRaises(UnicodeEncodeError):
            practice.replace_report(self.path, "bad \ud800")
        self.assertEqual(self.path.read_bytes(), b"old")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])


if __name__ == "__main__":
    unittest.main()
