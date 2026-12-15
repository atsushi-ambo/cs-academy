"""Exercises for "Modules, packages, and pip".

Replace each `raise NotImplementedError` with your solution.
"""


def parse_requirement(line):
    """Parse a requirements.txt line into (package_name, version_spec).

    Strip inline '#' comments and surrounding whitespace. Return None for
    blank or comment-only lines. If there is no version operator
    ('==', '>=', '<=', '!=', '~=', '>', '<'), return (package_name, '').

    >>> parse_requirement("requests==2.32.3 # http client")
    ('requests', '==2.32.3')
    >>> parse_requirement("pytest")
    ('pytest', '')
    """
    raise NotImplementedError


def module_to_path(module_name, is_package=False):
    """Convert a dotted Python module name to a relative file path.

    Raise ValueError if `module_name` is empty or any dot-separated segment is
    not a valid Python identifier.

    >>> module_to_path("netops.checks.http")
    'netops/checks/http.py'
    >>> module_to_path("netops.checks", is_package=True)
    'netops/checks/__init__.py'
    """
    raise NotImplementedError


def find_unpinned(requirements_text):
    """Return a list of package names in `requirements_text` lacking an exact '==' pin.

    Ignore blank and comment lines. Preserve order.

    >>> find_unpinned("requests==2.32.3\\npytest>=8.0\\nruff\\n")
    ['pytest', 'ruff']
    """
    raise NotImplementedError
