import runpy
import unittest
from io import StringIO

from pathlib import Path
from types import SimpleNamespace

source = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"
practice = SimpleNamespace(**runpy.run_path(str(source)))


class ParseSample(unittest.TestCase):
    def test_strips_host_and_allows_extra_fields(self):
        self.assertEqual(practice.parse_sample('{"host":" web ","status":204,"note":"NaN"}'),
                         ("web", 204))

    def test_valid_status_edges(self):
        self.assertEqual(practice.parse_sample('{"host":"db","status":100}'), ("db", 100))
        self.assertEqual(practice.parse_sample('{"host":"db","status":599}'), ("db", 599))

    def test_rejects_bad_json_and_wrong_shape(self):
        for line in ["{", "[]", "null", '{"status":200}', '{"host":"web"}']:
            with self.subTest(line=line), self.assertRaises(ValueError):
                practice.parse_sample(line)

    def test_rejects_nonstandard_numbers_even_in_ignored_fields(self):
        for value in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                practice.parse_sample('{"host":"db","status":200,"extra":' + value + '}')

    def test_rejects_wrong_types_and_ranges(self):
        for line in ['{"host":"   ","status":200}', '{"host":5,"status":200}',
                     '{"host":"web","status":"204"}', '{"host":"web","status":204.0}',
                     '{"host":"web","status":true}', '{"host":"web","status":99}',
                     '{"host":"web","status":600}']:
            with self.subTest(line=line), self.assertRaises(ValueError):
                practice.parse_sample(line)


class Summary(unittest.TestCase):
    def test_status_edges_and_duplicates(self):
        samples = [("db", 199), ("db", 200), ("db", 200), ("web", 299), ("web", 300)]
        original = samples[:]
        self.assertEqual(practice.summarize_samples(samples), (3, 2))
        self.assertEqual(samples, original)

    def test_empty_and_all_unhealthy(self):
        self.assertEqual(practice.summarize_samples([]), (0, 0))
        self.assertEqual(practice.summarize_samples([("db", 503), ("web", 404)]), (0, 2))


class HealthCLI(unittest.TestCase):
    def run_main(self, argv, text):
        original = argv[:]
        source, out, err = StringIO(text), StringIO(), StringIO()
        status = practice.main(argv, source, out, err)
        self.assertEqual(argv, original)
        return status, out.getvalue(), err.getvalue(), source.read()

    def test_healthy_with_blank_lines(self):
        self.assertEqual(
            self.run_main(["--summary"], '\n{"host":"db","status":204}\n   \n'),
            (0, "healthy=1 unhealthy=0\n", "", ""),
        )

    def test_unhealthy_with_no_final_newline(self):
        self.assertEqual(
            self.run_main(["--summary"], '{"host":"db","status":204}\n{"host":"db","status":503}'),
            (1, "healthy=1 unhealthy=1\n", "", ""),
        )

    def test_bad_arguments_leave_input_unread(self):
        for argv in [[], ["--other"], ["--summary", "extra"]]:
            with self.subTest(argv=argv):
                self.assertEqual(self.run_main(argv, "unread"), (2, "", "usage: health --summary\n", "unread"))

    def test_error_uses_physical_line_and_no_partial_summary(self):
        self.assertEqual(
            self.run_main(["--summary"], '{"host":"db","status":204}\n\n{"host":"db","status":"204"}\nrest\n'),
            (2, "", "invalid sample at line 3\n", "rest\n"),
        )

    def test_blank_input(self):
        self.assertEqual(self.run_main(["--summary"], "  \n\n"), (2, "", "no samples\n", ""))

    def test_invalid_json_constant_uses_the_input_error_path(self):
        self.assertEqual(
            self.run_main(["--summary"], '{"host":"db","status":200,"extra":NaN}\n'),
            (2, "", "invalid sample at line 1\n", ""),
        )
