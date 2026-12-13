import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ParseEnvLines(unittest.TestCase):
    def test_basic_and_equals_in_value(self):
        text = "# app settings\n\nPORT=8080\nTOKEN=abc=123\n"
        self.assertEqual(practice.parse_env_lines(text), {"PORT": "8080", "TOKEN": "abc=123"})

    def test_whitespace(self):
        text = "  ENV = prod \n  # comment\n"
        self.assertEqual(practice.parse_env_lines(text), {"ENV": "prod"})

    def test_empty(self):
        self.assertEqual(practice.parse_env_lines("\n# none\n"), {})


class ResolveCommand(unittest.TestCase):
    def test_first_match_wins(self):
        bins = {"/usr/local/bin/python3", "/usr/bin/python3"}
        self.assertEqual(
            practice.resolve_command("python3", "/usr/local/bin:/usr/bin", bins),
            "/usr/local/bin/python3",
        )

    def test_skip_empty_segment(self):
        bins = {"/bin/ls"}
        self.assertEqual(practice.resolve_command("ls", ":/usr/bin::/bin", bins), "/bin/ls")

    def test_not_found(self):
        self.assertIsNone(practice.resolve_command("uv", "/usr/bin:/bin", {"/bin/ls"}))


if __name__ == "__main__":
    unittest.main()
