import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exercises import practice as m


class PackContextBudget(unittest.TestCase):
    def test_prioritizes_pinned_then_priority_within_budget(self):
        items = [
            {"id": "raw_log", "tokens": 80, "priority": 1, "pinned": False},
            {"id": "agents_md", "tokens": 25, "priority": 2, "pinned": True},
            {"id": "failing_test", "tokens": 40, "priority": 8},
            {"id": "diff_stat", "tokens": 20, "priority": 8},
        ]
        snapshot = list(items)
        out = m.pack_context_budget(items, budget_tokens=90)
        self.assertEqual(items, snapshot)
        self.assertEqual(out["kept"], ["agents_md", "diff_stat", "failing_test"])
        self.assertEqual(out["dropped"], ["raw_log"])
        self.assertEqual(out["used_tokens"], 85)
        self.assertEqual(out["remaining_tokens"], 5)

    def test_rejects_invalid_budget_or_item(self):
        with self.assertRaisesRegex(ValueError, "^invalid context budget$"):
            m.pack_context_budget([], -1)
        with self.assertRaisesRegex(ValueError, "^invalid context budget$"):
            m.pack_context_budget([], True)
        with self.assertRaisesRegex(ValueError, "^invalid context budget$"):
            m.pack_context_budget([{"id": "x", "tokens": -5, "priority": 1}], 10)
        with self.assertRaisesRegex(ValueError, "^invalid context budget$"):
            m.pack_context_budget([{"id": "x", "tokens": 5, "priority": False}], 10)


class EvaluateToolPolicy(unittest.TestCase):
    def test_enforces_allowlist_path_jail_and_approval(self):
        allowed = {"read_file", "edit_file", "deploy"}
        req = {"deploy"}
        self.assertEqual(
            m.evaluate_tool_policy({"tool": "rm_rf"}, "/tmp/repo", allowed, req),
            {"decision": "deny", "reason": "tool_not_allowed"},
        )
        self.assertEqual(
            m.evaluate_tool_policy({"tool": "read_file", "path": "../repo-evil/a.py"}, "/tmp/repo", allowed, req),
            {"decision": "deny", "reason": "path_outside_workspace"},
        )
        self.assertEqual(
            m.evaluate_tool_policy({"tool": "read_file", "path": "src/main.py"}, "/tmp/repo", allowed, req),
            {"decision": "allow", "reason": "ok"},
        )
        self.assertEqual(
            m.evaluate_tool_policy({"tool": "deploy"}, "/tmp/repo", allowed, req),
            {"decision": "needs_approval", "reason": "approval_required"},
        )
        self.assertEqual(
            m.evaluate_tool_policy({"tool": "deploy", "approved": True}, "/tmp/repo", allowed, req),
            {"decision": "allow", "reason": "ok"},
        )

    def test_rejects_invalid_tool_call(self):
        with self.assertRaisesRegex(ValueError, "^invalid tool call$"):
            m.evaluate_tool_policy({"tool": "  "}, "/tmp/repo", set(), set())
        with self.assertRaisesRegex(ValueError, "^invalid tool call$"):
            m.evaluate_tool_policy({"tool": "read_file"}, "", {"read_file"}, set())


class AuditAgentDiff(unittest.TestCase):
    def test_approves_clean_verified_diff(self):
        diff = "--- a/app.py\n+++ b/app.py\n-return 1\n+return 2\n"
        events = ["repro_failed", "patch_applied", "tests_passed", "runtime_checked"]
        self.assertEqual(
            m.audit_agent_diff(["src/app.py"], diff, events),
            {"approved": True, "findings": []},
        )

    def test_flags_protected_path_unsafe_pattern_assertion_and_order(self):
        diff = "--- a/t.py\n+++ b/t.py\n-assert x == 1\n+subprocess.run(cmd, shell=True)\n"
        events = ["patch_applied", "repro_failed", "tests_passed", "runtime_checked"]
        out = m.audit_agent_diff([".github/workflows/ci.yml", "src/t.py"], diff, events)
        self.assertFalse(out["approved"])
        self.assertEqual(
            out["findings"],
            [
                "assertion_removed",
                "incomplete_verification",
                "protected_path_modified",
                "unsafe_code_pattern",
            ],
        )

    def test_allows_replacing_assertion_and_rejects_invalid_input(self):
        diff = "--- a/t.py\n+++ b/t.py\n-self.assertEqual(a, 1)\n+self.assertEqual(a, 2)\n"
        events = ["repro_failed", "patch_applied", "tests_passed", "runtime_checked"]
        self.assertTrue(m.audit_agent_diff(["tests/test_app.py"], diff, events)["approved"])
        with self.assertRaisesRegex(ValueError, "^invalid audit input$"):
            m.audit_agent_diff("src/app.py", diff, events)


if __name__ == "__main__":
    unittest.main()
