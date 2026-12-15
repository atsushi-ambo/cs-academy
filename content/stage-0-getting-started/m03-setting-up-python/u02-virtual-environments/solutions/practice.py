def parse_pyvenv_cfg(text):
    """
    Parse a pyvenv.cfg text into a dictionary of stripped key -> value pairs.
        Ignore blank lines and lines without '='.
        Split each line on the first '=' and strip spaces around key and value.
        Example: parse_pyvenv_cfg("home = /usr/bin\\nversion = 3.13.2\\n")
        returns {"home": "/usr/bin", "version": "3.13.2"}.
    """
    cfg = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or "=" not in line:
            continue
        key, value = line.split("=", 1)
        cfg[key.strip()] = value.strip()
    return cfg


def find_conflicts(env_a, env_b):
    """
    Return a sorted list of package names that have different versions in env_a and env_b.
        env_a and env_b map package name (str) -> version (str).
        Only packages present in BOTH environments with unequal versions are conflicts.
        Example: find_conflicts({"a": "1.0", "b": "2.0"}, {"a": "1.0", "b": "3.0", "c": "1.0"})
        returns ["b"].
    """
    conflicts = [
        pkg for pkg in env_a
        if pkg in env_b and env_a[pkg] != env_b[pkg]
    ]
    return sorted(conflicts)
