import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TrimMessages(unittest.TestCase):
    def test_preserves_system_and_newest_turns(self):
        msgs = [
            {"role": "system", "content": "Rules", "tokens": 20},
            {"role": "user", "content": "Old", "tokens": 30},
            {"role": "assistant", "content": "Reply", "tokens": 25},
            {"role": "user", "content": "New", "tokens": 20},
        ]
        snapshot = [dict(m) for m in msgs]
        result = practice.trim_messages(msgs, 70)
        self.assertEqual([m["content"] for m in result], ["Rules", "Reply", "New"])
        self.assertEqual(msgs, snapshot)

    def test_stops_at_first_overflowing_message(self):
        msgs = [
            {"role": "user", "content": "Small old", "tokens": 5},
            {"role": "assistant", "content": "Huge", "tokens": 80},
            {"role": "user", "content": "Recent", "tokens": 15},
        ]
        result = practice.trim_messages(msgs, 30)
        self.assertEqual([m["content"] for m in result], ["Recent"])

    def test_system_exceeds_budget_or_empty(self):
        msgs = [{"role": "system", "content": "Long rules", "tokens": 50}]
        self.assertEqual(practice.trim_messages(msgs, 40), [])
        self.assertEqual(practice.trim_messages([], 100), [])


class BuildToolSchema(unittest.TestCase):
    def test_builds_expected_structure_without_mutating_inputs(self):
        props = {"city": {"type": "string"}, "days": {"type": "integer"}}
        req = ["city"]
        schema = practice.build_tool_schema("forecast", "Get forecast", props, req)
        self.assertEqual(
            schema,
            {
                "type": "function",
                "function": {
                    "name": "forecast",
                    "description": "Get forecast",
                    "parameters": {
                        "type": "object",
                        "properties": {"city": {"type": "string"}, "days": {"type": "integer"}},
                        "required": ["city"],
                    },
                },
            },
        )
        schema["function"]["parameters"]["required"].append("days")
        self.assertEqual(req, ["city"])

    def test_rejects_unknown_required_property(self):
        with self.assertRaisesRegex(ValueError, "^unknown required property$"):
            practice.build_tool_schema("lookup", "Find item", {"id": {"type": "string"}}, ["id", "missing"])


class AssembleSseStream(unittest.TestCase):
    def test_assembles_deltas_and_stops_at_done(self):
        lines = [
            "",
            ": keep-alive",
            "event: message",
            'data: {"delta": "Hello"}',
            'data: {"delta": ", world"}',
            "data: [DONE]",
            'data: {"delta": " trailing"}',
        ]
        self.assertEqual(practice.assemble_sse_stream(lines), "Hello, world")

    def test_handles_missing_or_non_string_delta_and_empty_stream(self):
        lines = [
            'data: {}',
            'data: {"delta": null}',
            'data: {"delta": "ok"}',
        ]
        self.assertEqual(practice.assemble_sse_stream(lines), "ok")
        self.assertEqual(practice.assemble_sse_stream([]), "")
