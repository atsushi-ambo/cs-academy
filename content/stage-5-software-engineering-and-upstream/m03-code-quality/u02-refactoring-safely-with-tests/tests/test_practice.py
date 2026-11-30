import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    setup = PRACTICE.with_name(name + "_setup.py")
    namespace = runpy.run_path(str(setup)) if setup.is_file() else {}
    return runpy.run_path(str(PRACTICE), init_globals=namespace)[name]


class ContractHoldsTests(unittest.TestCase):
    def test_catches_both_boundary_and_flag_regressions(self):
        check = load("contract_holds")
        cases = [(4, False, False), (5, False, True), (7, True, False)]
        self.assertIs(check(lambda minutes, flag: minutes >= 5 and not flag, cases), True)
        self.assertIs(check(lambda minutes, flag: minutes > 5 and not flag, cases), False)
        self.assertIs(check(lambda minutes, flag: minutes >= 5, cases), False)
        self.assertEqual(cases, [(4, False, False), (5, False, True), (7, True, False)])

    def test_no_cases_and_first_mismatch(self):
        check = load("contract_holds")
        seen = []

        def returns_int(minutes, flag):
            seen.append(minutes)
            return 1

        self.assertIs(check(returns_int, []), True)
        self.assertEqual(seen, [])
        self.assertIs(check(returns_int, [(8, False, True), (9, False, True)]), False)
        self.assertEqual(seen, [8])


class PageRequiredTests(unittest.TestCase):
    def test_same_results_as_legacy_rule(self):
        page = load("page_required")
        for minutes in (0, 4, 5, 6, 30):
            for acknowledged in (False, True):
                expected = False if minutes < 5 or acknowledged else True
                self.assertIs(page(minutes, acknowledged), expected)

    def test_function_body_is_one_return(self):
        import ast
        import inspect

        source = inspect.getsource(load("page_required"))
        body = ast.parse(source).body[0].body
        if body and isinstance(body[0], ast.Expr):
            first = body[0].value
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                body = body[1:]
        self.assertEqual(len(body), 1, "Use a single return to express the rule.")
        self.assertIsInstance(body[0], ast.Return)


class PageNamesTests(unittest.TestCase):
    def test_preserves_order_duplicates_and_input(self):
        names = load("page_names")
        events = [("db", 5, False), ("cache", 12, True), ("db", 7, False),
                  ("api", 4, False), ("web", 9, False)]
        original = events[:]
        self.assertEqual(names(events), ["db", "db", "web"])
        self.assertEqual(events, original)
        self.assertEqual(names([]), [])

    def test_report_uses_the_rule_even_if_it_changes(self):
        names = load("page_names")
        seen = []

        def fake_rule(minutes, acknowledged):
            seen.append((minutes, acknowledged))
            return minutes == 2

        names.__globals__["page_required"] = fake_rule
        self.assertEqual(names([("db", 6, False), ("api", 2, True)]), ["api"])
        self.assertEqual(seen, [(6, False), (2, True)])


if __name__ == "__main__":
    unittest.main()
