def parse_error_summary(traceback_text):
    """
    Parse the last non-empty line of a Python traceback into (error_type, message).
        If the line contains ':', split on the FIRST ':' and strip both parts.
        If there is no ':', return (line, "").
        Example: parse_error_summary("Traceback...\\nKeyError: 'port'\\n")
        returns ("KeyError", "'port'").
    """
    raise NotImplementedError


def find_user_frame(traceback_text, project_prefix):
    """
    Find the LAST stack frame in traceback_text whose file path starts with project_prefix.
        Stack frame lines look like: '  File "/app/main.py", line 12, in main'
        Return (file_path, line_number_int) for the last matching frame, or None.
        Example: for prefix "/app/", returns ("/app/main.py", 12).
    """
    raise NotImplementedError
