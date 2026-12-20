import json
import unittest
from unittest.mock import patch

from app.ai import (
    AIBridge,
    AIError,
    default_invoke,
    extract_json_object,
    load_raw_settings,
    resolve_provider,
    save_settings,
    validate_drill,
)
from app.learning import Learning
from app.server import TEST_PORT

from .http_support import socketpair_api
from .support import LISTS, AcademyCase, result


class AIUnitTest(AcademyCase):
    def test_settings_masking_validation_and_provider_resolution(self):
        with self.store.transaction() as db:
            saved = save_settings(db, {
                "provider": "gemini_api",
                "model": "gemini-2.5-flash",
                "api_key": "secret-key-123",
                "language": "ja",
            })
            self.assertNotIn("api_key", saved)
            self.assertTrue(saved["api_key_set"])
            self.assertEqual(load_raw_settings(db)["api_key"], "secret-key-123")

            # Saving other fields with empty api_key keeps existing secret.
            kept = save_settings(db, {"provider": "auto", "model": "fast"})
            self.assertTrue(kept["api_key_set"])

            cleared = save_settings(db, {"provider": "auto", "clear_api_key": True})
            self.assertFalse(cleared["api_key_set"])

            with self.assertRaises(AIError):
                save_settings(db, {"base_url": "file:///etc/passwd"})
            with self.assertRaises(AIError):
                save_settings(db, {"custom_cmd": "unterminated 'quote"})

        with patch("app.ai.shutil.which", side_effect=lambda name: f"/usr/bin/{name}" if name == "agy" else None):
            with patch.dict("os.environ", {}, clear=True):
                self.assertEqual(resolve_provider({"provider": "auto"}), "agy")

        with patch("app.ai.shutil.which", return_value=None):
            with patch.dict("os.environ", {}, clear=True):
                with self.assertRaises(AIError) as ctx:
                    resolve_provider({"provider": "auto"})
                self.assertEqual(ctx.exception.status, 503)

    def test_cli_invoker_builds_safe_argv_without_shell(self):
        captured = {}

        def fake_run(argv, **kwargs):
            captured["argv"] = argv
            captured["kwargs"] = kwargs
            return type("Completed", (), {"returncode": 0, "stdout": "OK\n", "stderr": ""})()

        with patch("app.ai.shutil.which", return_value="/usr/local/bin/agy"):
            with patch("app.ai.subprocess.run", side_effect=fake_run):
                out = default_invoke("agy", "Hello $(rm -rf /)", {"model": "fast"}, timeout=30)
        self.assertEqual(out, "OK")
        self.assertEqual(captured["argv"][:4], ["/usr/local/bin/agy", "-p", "Hello $(rm -rf /)", "--output-format"])
        self.assertNotIn("shell", captured["kwargs"])

        with patch("app.ai.shutil.which", return_value="/usr/local/bin/codex"):
            with patch("app.ai.subprocess.run", side_effect=fake_run):
                out = default_invoke("codex", "Prompt via stdin", {}, timeout=30)
        self.assertEqual(out, "OK")
        self.assertEqual(captured["argv"], ["/usr/local/bin/codex", "exec", "--skip-git-repo-check", "-"])
        self.assertEqual(captured["kwargs"]["input"], "Prompt via stdin")

    def test_drill_extraction_and_validation(self):
        quiz_raw = 'Here is it:\n```json\n' + json.dumps({
            "title": "Q1", "prompt": "What is O(1)?", "code": "",
            "choices": [{"text": f"c{i}", "why": f"w{i}"} for i in range(4)],
            "answer": 1,
        }) + "\n```"
        quiz = validate_drill("quiz", extract_json_object(quiz_raw))
        self.assertEqual(quiz["answer"], 1)

        code = validate_drill("code", {
            "title": "Sum evens", "task": "Return sum of evens.",
            "starter": "def sum_evens(xs):\n    return 0",
            "tests": "assert sum_evens([1, 2, 4]) == 6\nassert sum_evens([]) == 0",
            "hints": ["Filter even numbers"],
        })
        self.assertEqual(len(code["hints"]), 3)

        with self.assertRaises(AIError):
            validate_drill("code", {
                "title": "Bad", "task": "Missing assert",
                "starter": "def f():\n    return 1",
                "tests": "x = 1 + 1",
            })

    def test_bridge_test_connection(self):
        bridge = AIBridge(invoker=lambda pid, prompt, settings, timeout: "OK")
        with patch("app.ai.shutil.which", return_value="/bin/agy"):
            res = bridge.test_connection({"provider": "agy"})
        self.assertTrue(res["ok"])
        self.assertEqual(res["provider"], "agy")
        self.assertEqual(res["reply"], "OK")


class AIHTTPTest(AcademyCase):
    def setUp(self):
        super().setUp()
        self.prompts = []
        self.inline_calls = []

        def fake_invoker(provider_id, prompt, settings, timeout):
            self.prompts.append((provider_id, prompt))
            if "前回の出力は次の検証エラー" in prompt and '"tests":' in prompt:
                return json.dumps({
                    "title": "Double items",
                    "task": "Return doubled elements.",
                    "starter": "def double_all(xs):\n    return []",
                    "tests": "assert double_all([1, 3]) == [2, 6]\nassert double_all([]) == []",
                    "solution": "def double_all(xs):\n    return [x * 2 for x in xs]",
                    "explanation": "Use list comprehension.",
                    "hints": ["h1", "h2", "h3"],
                })
            if "JSON スキーマ" in prompt and '"tests":' in prompt:
                return "not valid json first attempt"
            if "JSON スキーマ" in prompt and '"choices":' in prompt:
                return json.dumps({
                    "title": "List index check", "prompt": "What does xs[-1] return?",
                    "code": "xs = [10, 20]",
                    "choices": [{"text": f"opt {i}", "why": f"reason {i}"} for i in range(4)],
                    "answer": 2,
                })
            if "JSON スキーマ" in prompt and '"rubric":' in prompt:
                return json.dumps({
                    "title": "Explain mutability", "prompt": "Why are lists mutable?",
                    "rubric": ["Mentions in-place change", "Mentions reference"],
                    "model_answer": "Lists mutate the shared object in place.",
                })
            if "教材ライター" in prompt:
                return "## Deep Dive\nLists store dynamic object references."
            if "採点・添削" in prompt:
                return "1. 評価: ✅ Good explanation"
            return "OK — list stores references."

        def fake_inline(source, test_body=None, stdin=None):
            self.inline_calls.append((source, test_body, stdin))
            if test_body is not None:
                ok = "[x * 2 for x in xs]" in source
                return result("passed" if ok else "failed", stderr="OK" if ok else "AssertionError")
            return result("passed", stdout=f"out:{stdin}\n")

        self.learning = Learning(
            self.store, clock=lambda: self.date,
            ai_invoker=fake_invoker, inline_runner=fake_inline,
        )
        self.api = socketpair_api(self.learning)

    def test_ai_security_guards_and_full_study_flow(self):
        self.assertEqual(self.api.request("/api/ai/ask")[0], 405)
        self.assertEqual(self.api.request("/api/ai/status", method="POST", body={})[0], 405)
        status_code, _, _ = self.api.request(
            "/api/ai/settings", method="POST", body={"provider": "auto"}, token=None,
        )
        self.assertEqual(status_code, 403)
        self.assertEqual(self.api.request("/api/ai/unit?unit=unknown.unit")[0], 404)
        self.assertEqual(self.api.request("/api/ai/status", host=f"127.0.0.1:{TEST_PORT}")[0], 200)

        with patch("app.ai.shutil.which", side_effect=lambda name: f"/usr/bin/{name}" if name == "agy" else None):
            st = self.api.get("/api/ai/status")
            self.assertEqual(st["resolved_provider"], "agy")
            test_res = self.api.post("/api/ai/test", {"provider": "agy"})
            self.assertTrue(test_res["ok"])

            # Q&A flow with live step + code + output context
            ask_res = self.api.post("/api/ai/ask", {
                "unit": LISTS,
                "question": "Why does append mutate?",
                "step": f"{LISTS}/st02",
                "code": "a = [1]; a.append(2)",
                "output": "[1, 2]",
            })
            self.assertEqual(ask_res["provider"], "agy")
            self.assertEqual(len(ask_res["messages"]), 2)
            self.assertIn("a.append(2)", self.prompts[-1][1])

            # Supplement flow + appears in reference & library
            sup = self.api.post("/api/ai/supplement", {"unit": LISTS, "kind": "deep_dive", "focus": "aliases"})
            self.assertIn("Deep Dive", sup["body"])
            ref = self.api.get(f"/api/reference?unit={LISTS}")
            self.assertTrue(ref["lesson"])
            self.assertTrue(ref["handson"])
            self.assertEqual(len(ref["supplements"]), 1)

            # Drill flow: code (with JSON repair retry), quiz, explain
            code_drill = self.api.post("/api/ai/generate", {"unit": LISTS, "kind": "code", "difficulty": "basic"})
            self.assertEqual(code_drill["title"], "Double items")
            run_out = self.api.post("/api/ai/drill/run", {
                "id": code_drill["id"], "action": "run", "source": "print(1)", "stdin": "abc",
            })
            self.assertFalse(run_out["complete"])
            self.assertEqual(run_out["execution"]["stdout"], "out:abc\n")

            fail_out = self.api.post("/api/ai/drill/run", {
                "id": code_drill["id"], "action": "tests", "source": "def double_all(xs): return []",
            })
            self.assertFalse(fail_out["complete"])
            pass_out = self.api.post("/api/ai/drill/run", {
                "id": code_drill["id"], "action": "tests",
                "source": "def double_all(xs):\n    return [x * 2 for x in xs]",
            })
            self.assertTrue(pass_out["complete"])

            quiz_drill = self.api.post("/api/ai/generate", {"unit": LISTS, "kind": "quiz"})
            self.assertEqual(quiz_drill["definition"]["answer"], 2)
            self.assertTrue(self.api.post("/api/ai/drill/complete", {"id": quiz_drill["id"]})["completed"])

            review_res = self.api.post("/api/ai/review", {
                "unit": LISTS,
                "prompt": "Why are lists mutable?",
                "rubric": ["Mentions references"],
                "response": "Lists update their shared array buffer in place.",
            })
            self.assertIn("Good explanation", review_res["feedback"])

            lib = self.api.get("/api/ai/library")
            self.assertEqual(len(lib["supplements"]), 1)
            self.assertEqual(len(lib["drills"]), 2)

            # Backup + restore preserves all AI tables cleanly
            snap = self.api.post("/api/backup", {})["backup"]
            self.api.post("/api/ai/clear", {"unit": LISTS})
            self.api.post("/api/ai/supplement/delete", {"id": sup["id"]})
            self.api.post("/api/ai/drill/delete", {"id": quiz_drill["id"]})
            self.assertEqual(len(self.api.get(f"/api/ai/unit?unit={LISTS}")["messages"]), 0)
            self.api.post("/api/restore", {"backup": snap, "confirm": True})
            restored = self.api.get(f"/api/ai/unit?unit={LISTS}")
            self.assertEqual(len(restored["messages"]), 2)
            self.assertEqual(len(restored["supplements"]), 1)
            self.assertEqual(len(restored["drills"]), 2)


if __name__ == "__main__":
    unittest.main()
