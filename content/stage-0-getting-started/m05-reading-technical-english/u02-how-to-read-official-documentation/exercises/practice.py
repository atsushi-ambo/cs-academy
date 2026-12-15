def parse_signature(signature):
    """
    Parse a simplified doc signature like "dict.get(key, default=None)".
        Return a dictionary:
        {"name": <func_name>, "required": [<names>], "optional": [<names>]}
        Parameters without '=' go into "required"; parameters with '=' go into
        "optional" (keeping only the parameter name before '=').
        If there are no parameters ("list.clear()"), both lists are empty.
        Example: parse_signature("dict.get(key, default=None)")
        -> {"name": "dict.get", "required": ["key"], "optional": ["default"]}.
    """
    raise NotImplementedError


def feature_status(added, deprecated, current):
    """
    Check whether a documented feature is available in the current Python version.
        added and current are "major.minor" strings (e.g. "3.9", "3.13").
        deprecated is a "major.minor" string or None.
        Compare numerically as (major, minor) tuples:
        - If current < added, return "too_old".
        - Else if deprecated is not None and current >= deprecated, return "deprecated".
        - Otherwise return "available".
        Example: feature_status("3.9", None, "3.13") returns "available".
    """
    raise NotImplementedError
