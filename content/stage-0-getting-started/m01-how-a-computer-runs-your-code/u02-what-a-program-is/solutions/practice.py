def count_statements(source):
    """
    Count executable lines in a small source code string.
        Ignore blank lines (empty or spaces only) and lines whose first
        non-space character is '#'.
        Example: count_statements("# note\\n\\nx = 1\\nprint(x)") returns 2.
    """
    count = 0
    for line in source.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            count += 1
    return count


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
    memory = {}
    outputs = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == "SET":
            memory[parts[1]] = int(parts[2])
        elif cmd == "ADD":
            memory[parts[1]] = memory[parts[1]] + int(parts[2])
        elif cmd == "PRINT":
            outputs.append(str(memory[parts[1]]))
    return outputs
