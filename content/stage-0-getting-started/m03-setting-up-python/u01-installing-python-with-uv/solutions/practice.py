def meets_min_version(installed, minimum):
    """
    Return True if installed version is greater than or equal to minimum.
        Both arguments are dot-separated version strings like "3.13.1" or "3.9".
        Compare numerically (e.g. (3, 13, 1) >= (3, 9, 0)).
        Example: meets_min_version("3.13.0", "3.9") returns True.
        Example: meets_min_version("3.9.5", "3.13") returns False.
    """
    inst_parts = [int(p) for p in installed.split(".")]
    min_parts = [int(p) for p in minimum.split(".")]
    while len(inst_parts) < len(min_parts):
        inst_parts.append(0)
    while len(min_parts) < len(inst_parts):
        min_parts.append(0)
    return tuple(inst_parts) >= tuple(min_parts)


def select_python(installed_versions, requested_prefix):
    """
    Choose the highest installed version matching requested_prefix.
        installed_versions is a list of version strings like ["3.11.8", "3.13.1", "3.13.10"].
        requested_prefix is a prefix like "3.13" or "3.13.1".
        A version matches if it equals requested_prefix or starts with requested_prefix + ".".
        Return the highest matching version string by numeric comparison, or None if none match.
        Example: select_python(["3.13.2", "3.13.10", "3.12.5"], "3.13") -> "3.13.10".
    """
    matches = [
        v for v in installed_versions
        if v == requested_prefix or v.startswith(requested_prefix + ".")
    ]
    if not matches:
        return None
    return max(matches, key=lambda v: tuple(int(p) for p in v.split(".")))
