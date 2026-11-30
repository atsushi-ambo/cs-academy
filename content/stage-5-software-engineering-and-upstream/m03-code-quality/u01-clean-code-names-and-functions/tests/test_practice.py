import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    setup = PRACTICE.with_name(name + "_setup.py")
    namespace = runpy.run_path(str(setup)) if setup.is_file() else {}
    return runpy.run_path(str(PRACTICE), init_globals=namespace)[name]


class NeedsRetryTests(unittest.TestCase):
    def test_retry_requires_a_failure_and_room(self):
        from contextlib import redirect_stdout
        from io import StringIO

        decide = load("needs_retry")
        output = StringIO()
        with redirect_stdout(output):
            self.assertIs(decide(True, 1, 2), True)
            self.assertIs(decide(False, 1, 2), False)
        self.assertEqual(output.getvalue(), "")

    def test_exact_cap_and_zero_cap(self):
        decide = load("needs_retry")
        self.assertIs(decide(True, 2, 2), False)
        self.assertIs(decide(True, 0, 0), False)
        self.assertIs(decide(True, 5, 2), False)


class RetryLabelTests(unittest.TestCase):
    def test_labels_are_returned(self):
        label = load("retry_label")
        self.assertEqual(label(True), "retry")
        self.assertEqual(label(False), "stop")

    def test_no_output_side_effect(self):
        from contextlib import redirect_stdout
        from io import StringIO

        label = load("retry_label")
        output = StringIO()
        with redirect_stdout(output):
            label(False)
        self.assertEqual(output.getvalue(), "")


class RetryReportTests(unittest.TestCase):
    def test_calls_supplied_rules_in_order(self):
        report = load("retry_report")
        seen = []

        def decide(failed, attempts, cap):
            seen.append(("decide", failed, attempts, cap))
            return attempts == cap

        def label(can_retry):
            seen.append(("label", can_retry))
            return "again" if can_retry else "done"

        jobs = [("a", True, 1), ("b", False, 2)]
        self.assertEqual(report(jobs, 2, decide, label), [("a", "done"), ("b", "again")])
        self.assertEqual(seen, [("decide", True, 1, 2), ("label", False),
                                ("decide", False, 2, 2), ("label", True)])
        self.assertEqual(jobs, [("a", True, 1), ("b", False, 2)])

    def test_empty_jobs_never_use_the_rules(self):
        report = load("retry_report")

        def unexpected(*args):
            self.fail("There were no jobs to label.")

        self.assertEqual(report([], 5, unexpected, unexpected), [])


if __name__ == "__main__":
    unittest.main()
