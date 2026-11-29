def keep_lines(text, word):
    """
    Return each line that contains word, in the same order.
    text uses LF line breaks when there are breaks. The last line can have no break.
    word is a nonempty string with no line breaks. Match case exactly.
    Keep all original characters on each matched line.
    Like grep, end a matched last line with no LF by adding one.
    Example: keep_lines('OK\nWARN late\n', 'WARN') returns 'WARN late\n'.
    Example: keep_lines('WARN late', 'WARN') returns 'WARN late\n'.
    """
    kept = []
    for line in text.splitlines(keepends=True):
        if word in line:
            if not line.endswith("\n"):
                line = line + "\n"
            kept.append(line)
    return "".join(kept)


def redirect_output(files, name, stdout, mode):
    """
    Return a new dictionary of file names and text. Keep files unchanged.
    Set name to stdout if mode is '>'. If mode is '>>', add stdout after any
    text already at name. Treat a missing name as empty text.
    Keep all other entries. Only these two modes are used.
    Example: redirect_output({'r': 'A'}, 'r', 'B', '>>') returns {'r': 'AB'}.
    Example: redirect_output({'r': 'A'}, 'r', '', '>') returns {'r': ''}.
    """
    result = files.copy()
    if mode == ">>":
        result[name] = files.get(name, "") + stdout
    else:
        result[name] = stdout
    return result


def warning_count(text, word):
    """
    Model a line filter piped into wc -l. Return the number of lines
    that contain word. Match case exactly.
    text uses LF line breaks. word is nonempty with no line break.
    grep ends a matching final line with LF, so that line counts too.
    Example: warning_count('WARN a\nOK\nWARN b', 'WARN') returns 2.
    Example: warning_count('', 'WARN') returns 0.
    Use n = n + 1 to add one to a counter.
    """
    count = 0
    for line in text.splitlines(keepends=True):
        if word in line:
            count = count + 1
    return count
