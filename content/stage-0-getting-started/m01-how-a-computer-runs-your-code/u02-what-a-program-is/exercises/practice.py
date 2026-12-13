def count_statements(source):
    """
    Count executable lines in a small source code string.
        Ignore blank lines (empty or spaces only) and lines whose first
        non-space character is '#'.
        Example: count_statements("# note\\n\\nx = 1\\nprint(x)") returns 2.
    """
    raise NotImplementedError


def run_mini_program(lines):
    """
    Run a tiny line-by-line program and return a list of printed strings.
        Supported commands (separated by single spaces):
        - "SET <name> <int>" sets variable <name> to that integer.
        - "ADD <name> <int>" adds that integer to existing variable <name>.
        - "PRINT <name>" appends str(value) to the output list.
        Blank lines and lines starting with '#' are skipped.
        Example: run_mini_program(["SET a 2", "ADD a 3", "PRINT a"]) -> ["5"].
    """
    raise NotImplementedError
