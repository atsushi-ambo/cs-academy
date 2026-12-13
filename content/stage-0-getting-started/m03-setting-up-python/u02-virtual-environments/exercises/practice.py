def parse_pyvenv_cfg(text):
    """
    Parse a pyvenv.cfg text into a dictionary of stripped key -> value pairs.
        Ignore blank lines and lines without '='.
        Split each line on the first '=' and strip spaces around key and value.
        Example: parse_pyvenv_cfg("home = /usr/bin\\nversion = 3.13.2\\n")
        returns {"home": "/usr/bin", "version": "3.13.2"}.
    """
    raise NotImplementedError


def find_conflicts(env_a, env_b):
    """
    Return a sorted list of package names that have different versions in env_a and env_b.
        env_a and env_b map package name (str) -> version (str).
        Only packages present in BOTH environments with unequal versions are conflicts.
        Example: find_conflicts({"a": "1.0", "b": "2.0"}, {"a": "1.0", "b": "3.0", "c": "1.0"})
        returns ["b"].
    """
    raise NotImplementedError
