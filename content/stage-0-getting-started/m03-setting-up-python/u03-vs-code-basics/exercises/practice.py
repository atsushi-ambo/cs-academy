def merge_settings(user_settings, workspace_settings):
    """
    Merge VS Code User settings and Workspace settings into a new dictionary.
        Workspace settings override User settings for any shared key.
        Do not mutate user_settings or workspace_settings.
        Example: merge_settings({"tabSize": 4, "theme": "dark"}, {"tabSize": 2})
        returns {"tabSize": 2, "theme": "dark"}.
    """
    raise NotImplementedError


def trace_until_breakpoint(lines, breakpoint_line):
    """
    Run 1-based lines of "SET <name> <int>" and "ADD <name> <int>" until breakpoint_line.
        A breakpoint pauses BEFORE breakpoint_line executes (just like VS Code).
        Return the dictionary of variable values at the moment execution pauses
        (or after all lines finish if breakpoint_line is past the end).
        Example: trace_until_breakpoint(["SET x 10", "ADD x 5"], 2) returns {"x": 10}.
    """
    raise NotImplementedError
