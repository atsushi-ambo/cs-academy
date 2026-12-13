import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ValidateUserPayload(unittest.TestCase):
    def test_valid_payload(self):
        self.assertEqual(
            practice.validate_user_payload({"name": "Ada", "age": 36, "email": "ada@example.com"}),
            {},
        )

    def test_rejects_bool_age_and_bad_fields(self):
        errors = practice.validate_user_payload({"name": "   ", "age": True, "email": "@bad"})
        self.assertEqual(set(errors.keys()), {"name", "age", "email"})

    def test_rejects_out_of_range_age(self):
        errors = practice.validate_user_payload({"name": "Bob", "age": -1, "email": "b@x.io"})
        self.assertEqual(set(errors.keys()), {"age"})


class ErrorResponse(unittest.TestCase):
    def test_without_fields(self):
        self.assertEqual(
            practice.error_response(404, "not_found", "User not found"),
            (404, {"error": {"code": "not_found", "message": "User not found"}}),
        )

    def test_with_fields(self):
        self.assertEqual(
            practice.error_response(422, "validation_error", "Invalid input", {"age": "too low"}),
            (
                422,
                {
                    "error": {
                        "code": "validation_error",
                        "message": "Invalid input",
                        "fields": {"age": "too low"},
                    }
                },
            ),
        )


class ParseAndValidateJson(unittest.TestCase):
    def test_malformed_and_non_object_json(self):
        status, body = practice.parse_and_validate_json("{bad", lambda d: {})
        self.assertEqual(status, 400)
        self.assertEqual(body["error"]["code"], "invalid_json")

        status2, body2 = practice.parse_and_validate_json("[1, 2]", lambda d: {})
        self.assertEqual(status2, 400)
        self.assertEqual(body2["error"]["code"], "invalid_json")

    def test_validation_error_and_success(self):
        status, body = practice.parse_and_validate_json(
            '{"title": ""}', lambda d: {"title": "required"} if not d.get("title") else {}
        )
        self.assertEqual(status, 422)
        self.assertEqual(body["error"]["fields"], {"title": "required"})

        status_ok, data_ok = practice.parse_and_validate_json(
            '{"title": "ok"}', lambda d: {}
        )
        self.assertEqual(status_ok, 200)
        self.assertEqual(data_ok, {"title": "ok"})


if __name__ == "__main__":
    unittest.main()
