def parse_env_lines(text):
    """
    Parse KEY=VALUE lines into a dictionary.
        Skip blank lines and lines starting with '#' (after stripping spaces).
        Split each valid line on the FIRST '=' only so values with '=' stay intact.
        Strip whitespace around the key and value.
        Example: parse_env_lines("# cfg\\nPORT=8080\\nTOKEN=a=b") -> {"PORT": "8080", "TOKEN": "a=b"}.
    """
    raise NotImplementedError


def resolve_command(command, path_value, executables):
    """
    Simulate shell PATH lookup for a command name.
        path_value is a ':'-separated string of directory paths (skip empty entries).
        executables is a set of full executable paths like {"/usr/bin/python3"}.
        Search directories in path_value from left to right and return the first
        matching full path, or None if not found.
        Example: resolve_command("py", "/a:/b", {"/b/py"}) -> "/b/py".
    """
    raise NotImplementedError
