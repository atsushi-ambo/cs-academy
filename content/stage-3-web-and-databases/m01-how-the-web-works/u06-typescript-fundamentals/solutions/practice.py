def check_structural_shape(value, schema):
    def matches(item, expected):
        if expected == "bool":
            return isinstance(item, bool)
        if expected == "int":
            return type(item) is int
        if expected == "float":
            return type(item) is float
        if expected == "str":
            return isinstance(item, str)
        if expected == "list":
            return isinstance(item, list)
        if expected == "dict":
            return isinstance(item, dict)
        if expected == "none":
            return item is None
        raise ValueError(f"unsupported type: {expected}")

    for type_name in schema.values():
        if type_name not in {"bool", "int", "float", "str", "list", "dict", "none"}:
            raise ValueError(f"unsupported type: {type_name}")

    if not isinstance(value, dict):
        return {"ok": False, "missing": sorted(schema), "wrong_type": []}

    missing = sorted(k for k in schema if k not in value)
    wrong_type = sorted(k for k, t in schema.items() if k in value and not matches(value[k], t))
    return {"ok": not missing and not wrong_type, "missing": missing, "wrong_type": wrong_type}


def validate_union(payload, variants, tag_field="kind"):
    def matches(item, expected):
        if expected == "bool":
            return isinstance(item, bool)
        if expected == "int":
            return type(item) is int
        if expected == "float":
            return type(item) is float
        if expected == "str":
            return isinstance(item, str)
        if expected == "list":
            return isinstance(item, list)
        if expected == "dict":
            return isinstance(item, dict)
        if expected == "none":
            return item is None
        raise ValueError(f"unsupported type: {expected}")

    if not isinstance(payload, dict):
        return {"ok": False, "tag": None, "error": "not_an_object"}
    tag = payload.get(tag_field)
    if not isinstance(tag, str):
        return {"ok": False, "tag": None, "error": "missing_tag"}
    if tag not in variants:
        return {"ok": False, "tag": tag, "error": "unknown_tag"}

    schema = variants[tag]
    for name in sorted(schema):
        if name not in payload:
            return {"ok": False, "tag": tag, "error": f"missing_field:{name}"}
    for name in sorted(schema):
        if not matches(payload[name], schema[name]):
            return {"ok": False, "tag": tag, "error": f"wrong_type:{name}"}
    return {"ok": True, "tag": tag, "error": None}


def apply_utility_schema(schema, utility, keys=None):
    if utility == "Partial":
        return {k: {**meta, "optional": True} for k, meta in schema.items()}
    if utility == "Required":
        return {k: {**meta, "optional": False} for k, meta in schema.items()}
    if utility == "Readonly":
        return {k: {**meta, "readonly": True} for k, meta in schema.items()}
    if utility == "Pick":
        if keys is None:
            raise ValueError("keys required")
        result = {}
        for k in keys:
            if k not in schema:
                raise KeyError(k)
            result[k] = dict(schema[k])
        return result
    if utility == "Omit":
        if keys is None:
            raise ValueError("keys required")
        drop = set(keys)
        return {k: dict(meta) for k, meta in schema.items() if k not in drop}
    raise ValueError(f"unknown utility: {utility}")
