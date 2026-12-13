import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


SAMPLE_TB = """Traceback (most recent call last):
  File "/app/cli.py", line 20, in main
    run_job()
  File "/app/jobs.py", line 8, in run_job
    load_config()
  File "/usr/lib/python3.13/json/__init__.py", line 346, in loads
    raise ValueError("bad json: unexpected char")
ValueError: bad json: unexpected char
"""


class ParseErrorSummary(unittest.TestCase):
    def test_with_colon_in_message(self):
        self.assertEqual(
            practice.parse_error_summary(SAMPLE_TB),
            ("ValueError", "bad json: unexpected char"),
        )

    def test_without_message(self):
        tb = "Traceback (most recent call last):\nStopIteration\n"
        self.assertEqual(practice.parse_error_summary(tb), ("StopIteration", ""))


class FindUserFrame(unittest.TestCase):
    def test_last_user_frame(self):
        self.assertEqual(
            practice.find_user_frame(SAMPLE_TB, "/app/"),
            ("/app/jobs.py", 8),
        )

    def test_no_matching_frame(self):
        self.assertIsNone(practice.find_user_frame(SAMPLE_TB, "/opt/other/"))


if __name__ == "__main__":
    unittest.main()
