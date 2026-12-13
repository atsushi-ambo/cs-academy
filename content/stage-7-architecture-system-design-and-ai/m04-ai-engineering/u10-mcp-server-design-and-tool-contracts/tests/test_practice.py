import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FormatToolResult(unittest.TestCase):
    def test_formats_strings_and_dicts(self):
        self.assertEqual(
            practice.format_tool_result("ok"),
            {"content": [{"type": "text", "text": "ok"}], "isError": False},
        )
        self.assertEqual(
            practice.format_tool_result({"b": 2, "a": 1}, is_error=True),
            {"content": [{"type": "text", "text": '{"a": 1, "b": 2}'}], "isError": True},
        )


class ValidateToolArguments(unittest.TestCase):
    def test_validates_required_types_and_extra_keys(self):
        schema = {
            "required": ["ticket_id", "limit"],
            "properties": {
                "ticket_id": {"type": "string"},
                "limit": {"type": "integer"},
                "verbose": {"type": "boolean"},
            },
            "additionalProperties": False,
        }
        self.assertEqual(
            practice.validate_tool_arguments(schema, {"ticket_id": "T-1", "limit": 5}),
            [],
        )
        errors = practice.validate_tool_arguments(
            schema, {"limit": True, "extra": 1}
        )
        self.assertEqual(
            errors,
            [
                "invalid type for limit: expected integer",
                "missing required: ticket_id",
                "unexpected argument: extra",
            ],
        )
        self.assertEqual(
            practice.validate_tool_arguments(schema, ["not-a-dict"]),
            ["arguments must be an object"],
        )


class DispatchJsonrpc(unittest.TestCase):
    def setUp(self):
        def get_ticket(args):
            if args["id"] == "missing":
                raise LookupError("not found")
            return {"id": args["id"], "status": "open"}

        self.tools = {
            "zebra": {"description": "Z tool", "inputSchema": {}, "handler": lambda _: "z"},
            "get_ticket": {
                "description": "Fetch ticket",
                "inputSchema": {
                    "required": ["id"],
                    "properties": {"id": {"type": "string"}},
                    "additionalProperties": False,
                },
                "handler": get_ticket,
            },
        }

    def test_tools_list_and_call_and_errors(self):
        listed = practice.dispatch_jsonrpc(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, self.tools
        )
        self.assertEqual(
            [t["name"] for t in listed["result"]["tools"]], ["get_ticket", "zebra"]
        )

        ok = practice.dispatch_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "get_ticket", "arguments": {"id": "T-7"}},
            },
            self.tools,
        )
        self.assertFalse(ok["result"]["isError"])
        self.assertEqual(ok["result"]["content"][0]["text"], '{"id": "T-7", "status": "open"}')

        tool_err = practice.dispatch_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "get_ticket", "arguments": {"id": "missing"}},
            },
            self.tools,
        )
        self.assertTrue(tool_err["result"]["isError"])
        self.assertEqual(tool_err["result"]["content"][0]["text"], "not found")

        bad_params = practice.dispatch_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "get_ticket", "arguments": {"id": 123}},
            },
            self.tools,
        )
        self.assertEqual(bad_params["error"]["code"], -32602)

        unknown_method = practice.dispatch_jsonrpc(
            {"jsonrpc": "2.0", "id": 5, "method": "tools/nope"}, self.tools
        )
        self.assertEqual(unknown_method["error"]["code"], -32601)

        invalid_req = practice.dispatch_jsonrpc({"id": 6}, self.tools)
        self.assertEqual(invalid_req["error"]["code"], -32600)
