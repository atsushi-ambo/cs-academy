import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ChangeDir(unittest.TestCase):
    def test_parent(self):
        self.assertEqual(practice.change_dir("/home/user/app", ".."), "/home/user")

    def test_home(self):
        self.assertEqual(practice.change_dir("/tmp", "~", "/home/ada"), "/home/ada")
        self.assertEqual(practice.change_dir("/tmp", "", "/home/ada"), "/home/ada")

    def test_relative_nested(self):
        self.assertEqual(practice.change_dir("/app", "src/../tests"), "/app/tests")

    def test_root_and_absolute(self):
        self.assertEqual(practice.change_dir("/app", "/var/log"), "/var/log")
        self.assertEqual(practice.change_dir("/", "etc"), "/etc")


class MakeDir(unittest.TestCase):
    def test_create_new(self):
        existing = {"/", "/app"}
        result = practice.make_dir(existing, "/app", "src")
        self.assertEqual(result, ["/", "/app", "/app/src"])
        self.assertEqual(existing, {"/", "/app"})

    def test_at_root(self):
        self.assertEqual(practice.make_dir({"/"}, "/", "tmp"), ["/", "/tmp"])

    def test_duplicate(self):
        self.assertIsNone(practice.make_dir({"/", "/app"}, "/", "app"))


if __name__ == "__main__":
    unittest.main()
