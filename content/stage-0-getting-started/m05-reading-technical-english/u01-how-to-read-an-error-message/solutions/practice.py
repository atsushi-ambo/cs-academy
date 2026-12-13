def parse_error_summary(traceback_text):
    """
    Parse the last non-empty line of a Python traceback into (error_type, message).
        If the line contains ':', split on the FIRST ':' and strip both parts.
        If there is no ':', return (line, "").
        Example: parse_error_summary("Traceback...\\nKeyError: 'port'\\n")
        returns ("KeyError", "'port'").
    """
    lines = [line.strip() for line in traceback_text.splitlines() if line.strip()]
    last = lines[-1]
    if ":" not in last:
        return (last, "")
    err_type, msg = last.split(":", 1)
    return (err_type.strip(), msg.strip())


def find_user_frame(traceback_text, project_prefix):
    """
    Find the LAST stack frame in traceback_text whose file path starts with project_prefix.
        Stack frame lines look like: '  File "/app/main.py", line 12, in main'
        Return (file_path, line_number_int) for the last matching frame, or None.
        Example: for prefix "/app/", returns ("/app/main.py", 12).
    """
    found = None
    for raw in traceback_text.splitlines():
        line = raw.strip()
        if not line.startswith('File "'):
            continue
        after_quote = line[6:]
        path, rest = after_quote.split('", line ', 1)
        line_no = int(rest.split(",", 1)[0])
        if path.startswith(project_prefix):
            found = (path, line_no)
    return found
