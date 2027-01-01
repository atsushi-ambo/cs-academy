"""Exercises for "TypeScript types, unions, and generics".

Replace each `raise NotImplementedError` with your solution.
"""


def check_structural_shape(value, schema):
    """Validate `value` against a structural field-type `schema` dict.

    Supported type names: "str", "int", "float", "bool", "list", "dict", "none".
    Booleans must NOT match "int" or "float". Extra keys in `value` are allowed.
    Raise ValueError if `schema` contains an unsupported type name.

    Return {"ok": bool, "missing": sorted_list, "wrong_type": sorted_list}.

    >>> check_structural_shape({"id": 1, "extra": True}, {"id": "int", "name": "str"})
    {'ok': False, 'missing': ['name'], 'wrong_type': []}
    """
    raise NotImplementedError


def validate_union(payload, variants, tag_field="kind"):
    """Validate a discriminated union `payload` against `variants`.

    `variants` maps each allowed literal tag string to its required field schema.
    Return {"ok": bool, "tag": str | None, "error": str | None}.
    Error strings:
    - "not_an_object" if payload is not a dict
    - "missing_tag" if tag_field is absent or not a str
    - "unknown_tag" if payload[tag_field] is not in variants
    - "missing_field:<name>" (first missing key in sorted order)
    - "wrong_type:<name>" (first wrong-type key in sorted order)

    >>> validate_union({"kind": "ok", "data": "hi"}, {"ok": {"data": "str"}})
    {'ok': True, 'tag': 'ok', 'error': None}
    """
    raise NotImplementedError


def apply_utility_schema(schema, utility, keys=None):
    """Return a transformed copy of `schema` modeled after TypeScript utility types.

    Each value in `schema` is a dict: {"type": str, "optional": bool, "readonly": bool}.
    Supported utilities:
    - "Partial": set optional=True on all fields
    - "Required": set optional=False on all fields
    - "Readonly": set readonly=True on all fields
    - "Pick": keep only keys in `keys` (ValueError if keys is None, KeyError if missing)
    - "Omit": drop keys in `keys` (ValueError if keys is None)
    Raise ValueError for unknown utility names. Never mutate `schema` or its inner dicts.

    >>> apply_utility_schema({"id": {"type": "int", "optional": False, "readonly": False}}, "Partial")
    {'id': {'type': 'int', 'optional': True, 'readonly': False}}
    """
    raise NotImplementedError
