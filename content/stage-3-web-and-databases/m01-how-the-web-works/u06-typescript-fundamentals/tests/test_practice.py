import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exercises import practice as m


class CheckStructuralShape(unittest.TestCase):
    def test_valid_with_extra_fields(self):
        schema = {"id": "int", "email": "str", "active": "bool"}
        value = {"id": 7, "email": "a@example.com", "active": True, "role": "admin"}
        self.assertEqual(
            m.check_structural_shape(value, schema),
            {"ok": True, "missing": [], "wrong_type": []},
        )

    def test_missing_and_bool_as_int_rejected(self):
        schema = {"id": "int", "score": "float", "name": "str"}
        value = {"id": True, "score": False}
        self.assertEqual(
            m.check_structural_shape(value, schema),
            {"ok": False, "missing": ["name"], "wrong_type": ["id", "score"]},
        )

    def test_non_dict_and_unsupported_type(self):
        self.assertEqual(
            m.check_structural_shape(["not", "dict"], {"a": "str", "b": "int"}),
            {"ok": False, "missing": ["a", "b"], "wrong_type": []},
        )
        with self.assertRaises(ValueError):
            m.check_structural_shape({}, {"x": "decimal"})


class ValidateUnion(unittest.TestCase):
    VARIANTS = {
        "ok": {"body": "str"},
        "err": {"code": "int", "retry": "bool"},
    }

    def test_valid_variants(self):
        self.assertEqual(
            m.validate_union({"kind": "ok", "body": "created", "extra": 1}, self.VARIANTS),
            {"ok": True, "tag": "ok", "error": None},
        )
        self.assertEqual(
            m.validate_union({"kind": "err", "code": 503, "retry": True}, self.VARIANTS),
            {"ok": True, "tag": "err", "error": None},
        )

    def test_tag_and_object_errors(self):
        self.assertEqual(
            m.validate_union("oops", self.VARIANTS),
            {"ok": False, "tag": None, "error": "not_an_object"},
        )
        self.assertEqual(
            m.validate_union({"code": 500}, self.VARIANTS),
            {"ok": False, "tag": None, "error": "missing_tag"},
        )
        self.assertEqual(
            m.validate_union({"kind": "timeout"}, self.VARIANTS),
            {"ok": False, "tag": "timeout", "error": "unknown_tag"},
        )

    def test_missing_and_wrong_field_types(self):
        self.assertEqual(
            m.validate_union({"kind": "err", "retry": True}, self.VARIANTS),
            {"ok": False, "tag": "err", "error": "missing_field:code"},
        )
        self.assertEqual(
            m.validate_union({"kind": "err", "code": True, "retry": False}, self.VARIANTS),
            {"ok": False, "tag": "err", "error": "wrong_type:code"},
        )

    def test_custom_tag_field(self):
        variants = {"ping": {"seq": "int"}}
        self.assertEqual(
            m.validate_union({"type": "ping", "seq": 1}, variants, tag_field="type"),
            {"ok": True, "tag": "ping", "error": None},
        )


class ApplyUtilitySchema(unittest.TestCase):
    def setUp(self):
        self.schema = {
            "id": {"type": "int", "optional": False, "readonly": False},
            "email": {"type": "str", "optional": False, "readonly": False},
            "bio": {"type": "str", "optional": True, "readonly": False},
        }

    def test_partial_required_readonly_without_mutation(self):
        partial = m.apply_utility_schema(self.schema, "Partial")
        self.assertTrue(all(v["optional"] for v in partial.values()))
        self.assertFalse(self.schema["id"]["optional"])

        required = m.apply_utility_schema(partial, "Required")
        self.assertTrue(all(not v["optional"] for v in required.values()))

        readonly = m.apply_utility_schema(self.schema, "Readonly")
        self.assertTrue(all(v["readonly"] for v in readonly.values()))
        self.assertFalse(self.schema["id"]["readonly"])

    def test_pick_and_omit(self):
        picked = m.apply_utility_schema(self.schema, "Pick", keys=["id", "email"])
        self.assertEqual(set(picked), {"id", "email"})
        picked["id"]["optional"] = True
        self.assertFalse(self.schema["id"]["optional"])

        omitted = m.apply_utility_schema(self.schema, "Omit", keys=["bio"])
        self.assertEqual(set(omitted), {"id", "email"})

    def test_error_cases(self):
        with self.assertRaises(ValueError):
            m.apply_utility_schema(self.schema, "Pick")
        with self.assertRaises(ValueError):
            m.apply_utility_schema(self.schema, "Omit")
        with self.assertRaises(KeyError):
            m.apply_utility_schema(self.schema, "Pick", keys=["missing"])
        with self.assertRaises(ValueError):
            m.apply_utility_schema(self.schema, "Record")


if __name__ == "__main__":
    unittest.main()
