def merge_settings(user_settings, workspace_settings):
    """
    Merge VS Code User settings and Workspace settings into a new dictionary.
        Workspace settings override User settings for any shared key.
        Do not mutate user_settings or workspace_settings.
        Example: merge_settings({"tabSize": 4, "theme": "dark"}, {"tabSize": 2})
        returns {"tabSize": 2, "theme": "dark"}.
    """
    merged = dict(user_settings)
    merged.update(workspace_settings)
    return merged


def trace_until_breakpoint(lines, breakpoint_line):
    """
    Run 1-based lines of "SET <name> <int>" and "ADD <name> <int>" until breakpoint_line.
        A breakpoint pauses BEFORE breakpoint_line executes (just like VS Code).
        Return the dictionary of variable values at the moment execution pauses
        (or after all lines finish if breakpoint_line is past the end).
        Example: trace_until_breakpoint(["SET x 10", "ADD x 5"], 2) returns {"x": 10}.
    """
    state = {}
    for line_no, raw in enumerate(lines, start=1):
        if line_no == breakpoint_line:
            break
        parts = raw.split()
        if parts[0] == "SET":
            state[parts[1]] = int(parts[2])
        elif parts[0] == "ADD":
            state[parts[1]] = state[parts[1]] + int(parts[2])
    return state
